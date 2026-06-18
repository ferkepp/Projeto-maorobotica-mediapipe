import cv2
import mediapipe as mp
import time
import random
import sys
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# ── Modo demo: roda so a tela, sem conectar ao Arduino ───────
DEMO = ("--demo" in sys.argv) or ("--tela" in sys.argv)

if DEMO:
    class _MaoFake:
        def abrir_todos(self):        pass
        def abrir_fechar(self, *a):   pass
        def encerrar(self):           pass
    mao = _MaoFake()
    print(">>> MODO DEMO ATIVO — apenas a tela, sem Arduino <<<")
else:
    import servo_braco3d as mao

# ── Dimensoes ────────────────────────────────────────────────
CAM_W, CAM_H = 640, 480
PNL_W        = 300
W, H         = CAM_W + PNL_W, CAM_H

# ── Paleta BGR (OpenCV) ──────────────────────────────────────
FUNDO        = ( 8,   6,   6)
CYAN         = (220, 215,   0)
CYAN_ESC     = ( 50,  48,   0)
VERDE        = ( 55, 210,  55)
VERM         = ( 40,  40, 210)
BRANCO       = (235, 235, 235)
CINZA        = (120, 120, 120)
PAINEL_FUNDO = ( 16,  13,  13)
BORDA_CAM    = (160, 155,   0)

# ── Paleta RGB (PIL) ─────────────────────────────────────────
P_CYAN       = (  0, 215, 220)
P_VERDE      = ( 55, 210,  55)
P_VERM       = (210,  40,  40)
P_BRANCO     = (235, 235, 235)
P_CINZA      = (130, 130, 130)
P_FUNDO      = (  6,   6,   8)
P_LARANJA    = (255, 150,   0)

# ── Fontes PIL ───────────────────────────────────────────────
FONT_DIR = "C:/Windows/Fonts/"
def _load(nome, tam):
    for f in [nome, "bahnschrift.ttf", "consola.ttf", "arialbd.ttf"]:
        try: return ImageFont.truetype(FONT_DIR + f, tam)
        except: pass
    return ImageFont.load_default()

F_TITULO  = _load("bahnschrift.ttf", 24)
F_SUBTIT  = _load("bahnschrift.ttf", 13)
F_LABEL   = _load("bahnschrift.ttf", 15)
F_VALOR   = _load("bahnschrift.ttf", 13)
F_PEQ     = _load("bahnschrift.ttf", 11)
F_CAM_TIT = _load("bahnschrift.ttf", 14)

# ── MediaPipe ────────────────────────────────────────────────
mp_hands = mp.solutions.hands
Hands    = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)
CONEXOES = list(mp_hands.HAND_CONNECTIONS)

DEDOS = [
    {"nome": "Polegar",   "pino": 6,  "pct": 1.0},
    {"nome": "Indicador", "pino": 7,  "pct": 1.0},
    {"nome": "Medio",     "pino": 8,  "pct": 1.0},
    {"nome": "Anelar",    "pino": 9,  "pct": 1.0},
    {"nome": "Mindinho",  "pino": 10, "pct": 1.0},
]

# Cores por dedo BGR (polegar, indicador, medio, anelar, mindinho)
CORES_TIP = [
    (  0, 200, 255),   # polegar — laranja
    (220, 230,   0),   # indicador — ciano
    ( 60, 220,  60),   # medio — verde
    (200,   0, 200),   # anelar — roxo
    (220, 100,   0),   # mindinho — azul
]
GRUPOS_IDX = [range(1,5), range(5,9), range(9,13), range(13,17), range(17,21)]

def cor_idx(i):
    for g, (grupo, cor) in enumerate(zip(GRUPOS_IDX, CORES_TIP)):
        if i in grupo: return cor
    return (200, 200, 200)

# Conexoes extras para malha da palma
EXTRA_CON = [(5,9),(9,13),(13,17),(0,5),(0,17),(5,17)]

def linha_pontilhada(img, pt1, pt2, cor, espaco=9, raio=1):
    """Linha formada por pontinhos — efeito malha holografica."""
    dx, dy = pt2[0]-pt1[0], pt2[1]-pt1[1]
    dist = np.hypot(dx, dy)
    if dist < 1: return
    n = max(1, int(dist / espaco))
    for i in range(n+1):
        t  = i / n
        px = int(pt1[0] + t*dx)
        py = int(pt1[1] + t*dy)
        cv2.circle(img, (px, py), raio, cor, -1, cv2.LINE_AA)

def hud_target(img, center, cor, frame_n, raio=13):
    """Circulo de mira HUD estilo sci-fi nas pontas dos dedos."""
    # Glow externo
    cv2.circle(img, center, raio+6, cor, 1, cv2.LINE_AA)
    # Arcos cortados (efeito alvo)
    ang = (frame_n * 2) % 360
    cv2.ellipse(img, center, (raio+4, raio+4), ang,   20, 160, cor, 1, cv2.LINE_AA)
    cv2.ellipse(img, center, (raio+4, raio+4), ang,  200, 340, cor, 1, cv2.LINE_AA)
    # Anel interno
    cv2.circle(img, center, raio, cor, 1, cv2.LINE_AA)
    # Ponto central brilhante
    cv2.circle(img, center,  5, cor,           -1, cv2.LINE_AA)
    cv2.circle(img, center,  3, (255,255,255), -1, cv2.LINE_AA)

# ── Cores neon (BGR) ─────────────────────────────────────────
NEON     = (255, 220,  30)   # ciano eletrico
NEON_MAG = (255,  90, 230)   # magenta acento
ARMOR      = (235, 215,  60)   # (legado)
ARMOR_DIM  = (130, 110,  20)

# Estado das particulas de energia (persistente entre frames)
PARTICULAS = []

def ipt(v):  # numpy -> tupla de ints
    return (int(v[0]), int(v[1]))

def cantos_lock(img, x1, y1, x2, y2, L, cor, esp=2):
    """Caixa de rastreamento — apenas os cantos (estilo mira)."""
    for (px, py, sx, sy) in [(x1, y1, 1, 1), (x2, y1, -1, 1),
                              (x1, y2, 1, -1), (x2, y2, -1, -1)]:
        cv2.line(img, (px, py), (px + sx * L, py), cor, esp, cv2.LINE_AA)
        cv2.line(img, (px, py), (px, py + sy * L), cor, esp, cv2.LINE_AA)

# ── Efeito holograma sci-fi (esqueleto colorido pontilhado) ──
def holograma(img, pontos, frame_n):
    if not pontos:
        return

    todas_con = list(CONEXOES) + EXTRA_CON

    # ── 1. Glow difuso por baixo ───────────────────────────
    glow = np.zeros_like(img)
    for a, b in todas_con:
        if a < len(pontos) and b < len(pontos):
            cv2.line(glow, pontos[a], pontos[b], (180, 180, 0), 5)
    for pt in pontos:
        cv2.circle(glow, pt, 12, (210, 210, 0), -1)
    glow = cv2.GaussianBlur(glow, (21, 21), 0)
    cv2.addWeighted(glow, 0.50, img, 1.0, 0, img)

    # ── 2. Malha pontilhada (todas as conexoes) ────────────
    for a, b in todas_con:
        if a < len(pontos) and b < len(pontos):
            cor = cor_idx(a)
            linha_pontilhada(img, pontos[a], pontos[b], cor, espaco=8, raio=1)

    # ── 3. Particulas animadas nas conexoes ────────────────
    t = (frame_n * 0.08) % 1.0
    for a, b in CONEXOES:
        if a < len(pontos) and b < len(pontos):
            px = int(pontos[a][0] + t * (pontos[b][0] - pontos[a][0]))
            py = int(pontos[a][1] + t * (pontos[b][1] - pontos[a][1]))
            cv2.circle(img, (px, py), 3, (255, 255, 255), -1, cv2.LINE_AA)

    # ── 4. Nos nas articulacoes ────────────────────────────
    tips = {4, 8, 12, 16, 20}
    for i, pt in enumerate(pontos):
        if i in tips:
            continue
        cor = cor_idx(i)
        cv2.circle(img, pt, 5, cor,           -1, cv2.LINE_AA)
        cv2.circle(img, pt, 5, (255, 255, 255), 1, cv2.LINE_AA)
        cv2.circle(img, pt, 2, (255, 255, 255), -1, cv2.LINE_AA)

    # ── 5. HUD targets nas pontas dos dedos ────────────────
    for ti, (tip_id, cor) in enumerate(zip([4, 8, 12, 16, 20], CORES_TIP)):
        if tip_id < len(pontos):
            hud_target(img, pontos[tip_id], cor, frame_n + ti * 20)

    # ── 6. Scan line suave ─────────────────────────────────
    scan_y = int((frame_n * 3) % CAM_H)
    ov = img.copy()
    cv2.line(ov, (0, scan_y), (CAM_W, scan_y), (160, 180, 0), 1)
    cv2.addWeighted(ov, 0.25, img, 0.75, 0, img)

# ── Converte OpenCV ↔ PIL ────────────────────────────────────
def cv2pil(img): return Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
def pil2cv(pi):  return cv2.cvtColor(np.array(pi), cv2.COLOR_RGB2BGR)

# ── Desenho com PIL (fontes bonitas) ─────────────────────────
def desenhar_pil(canvas, dedos, fps, mao_det, frame_n):
    pil   = cv2pil(canvas)
    dr    = ImageDraw.Draw(pil)
    ox    = CAM_W    # offset x do painel

    # ── Cabecalho painel ──────────────────────────────────
    dr.text((ox+14, 8),  "MÃO ROBÓTICA",       font=F_TITULO, fill=P_CYAN)
    dr.text((ox+14, 36), "MediaPipe + Arduino UNO", font=F_SUBTIT, fill=P_CINZA)
    dr.line([(ox, 54),(W, 54)], fill=(55,50,50), width=1)

    # ── Status dos dedos ──────────────────────────────────
    dr.text((ox+14, 62), "STATUS DOS DEDOS", font=F_SUBTIT, fill=P_CINZA)
    dr.line([(ox+14, 78),(W-14, 78)], fill=(55,50,50), width=1)

    for i, d in enumerate(dedos):
        y0    = 84 + i * 74
        aberto= d["pct"] > 0.5
        cor   = P_VERDE if aberto else P_VERM
        estado= "ABERTO" if aberto else "FECHADO"
        pct_v = f"{int(d['pct']*100)}%"

        # Circulo indicador
        r = 6
        cx, cy = ox+18, y0+14
        dr.ellipse([(cx-r,cy-r),(cx+r,cy+r)], fill=cor)

        # Nome e estado
        dr.text((ox+32, y0+3),  d["nome"], font=F_LABEL, fill=P_BRANCO)
        dr.text((ox+32, y0+21), estado,    font=F_PEQ,   fill=cor)
        dr.text((W-42,  y0+3),  pct_v,     font=F_LABEL, fill=P_CYAN)

        # Barra progresso (fundo)
        bx1, by1, bx2, by2 = ox+14, y0+38, W-14, y0+48
        dr.rectangle([(bx1,by1),(bx2,by2)], fill=(35,32,32))
        # Barra preenchida
        fill_x = int(bx1 + (bx2-bx1)*max(0.0,min(1.0,d["pct"])))
        if fill_x > bx1:
            dr.rectangle([(bx1,by1),(fill_x,by2)], fill=cor)
        dr.rectangle([(bx1,by1),(bx2,by2)], outline=(55,52,52))

        dr.line([(ox+14, y0+58),(W-14, y0+58)], fill=(45,42,42), width=1)

    # ── Deteccao + FPS ────────────────────────────────────
    y_det = 84 + 5*74 + 4
    pulso = (frame_n // 15) % 2 == 0
    cor_d = P_VERDE if (mao_det and pulso) else ((0,100,0) if mao_det else (50,50,50))
    r = 6
    cx2, cy2 = ox+18, y_det+8
    dr.ellipse([(cx2-r,cy2-r),(cx2+r,cy2+r)], fill=cor_d)
    det_txt = "MÃO DETECTADA" if mao_det else "Aguardando..."
    dr.text((ox+32, y_det+1), det_txt, font=F_SUBTIT, fill=(P_VERDE if mao_det else P_CINZA))
    dr.line([(ox+14, y_det+22),(W-14, y_det+22)], fill=(55,50,50), width=1)

    cor_fps = P_VERDE if fps>20 else (P_LARANJA if fps>10 else P_VERM)
    dr.text((ox+14, y_det+28), f"FPS:  {fps:.0f}", font=F_VALOR, fill=cor_fps)

    # ── Rodape ────────────────────────────────────────────
    dr.line([(ox, H-38),(W, H-38)], fill=(55,50,50), width=1)
    dr.text((ox+14, H-30), "UNIFASIPE — ADS 2026",  font=F_PEQ, fill=P_CINZA)
    dr.text((ox+14, H-16), "ESC para encerrar",      font=F_PEQ, fill=(70,65,65))

    # ── Titulo camera (PIL para fonte bonita) ─────────────
    dr.text((12, 10), "Mão Robótica Controlada por Visão Computacional",
            font=F_CAM_TIT, fill=P_CYAN)

    return pil2cv(pil)

# ── Decoracoes OpenCV (rapidas, sem PIL) ─────────────────────
def decorar(canvas):
    # Cantos camera
    for px,py,dx,dy in [(4,4,1,0),(4,4,0,1),(CAM_W-4,4,-1,0),(CAM_W-4,4,0,1),
                         (4,H-4,1,0),(4,H-4,0,-1),(CAM_W-4,H-4,-1,0),(CAM_W-4,H-4,0,-1)]:
        cv2.line(canvas,(px,py),(px+dx*22,py+dy*22),BORDA_CAM,2,cv2.LINE_AA)
    # Barra escura sob titulo camera
    cv2.rectangle(canvas,(6,4),(CAM_W-6,28),(14,11,11),-1)
    # Painel fundo
    cv2.rectangle(canvas,(CAM_W,0),(W,H),PAINEL_FUNDO,-1)
    cv2.line(canvas,(CAM_W,0),(CAM_W,H),BORDA_CAM,1)
    # Cabecalho painel
    cv2.rectangle(canvas,(CAM_W,0),(W,54),(22,18,18),-1)

# ── Main ─────────────────────────────────────────────────────
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
cap.set(3, CAM_W)
cap.set(4, CAM_H)

print("Inicializando — arranque suave dos dedos...")
mao.arranque_suave()
print("Pronto! Pressione ESC para encerrar.")

t_ant   = time.time()
fps     = 0.0
frame_n = 0

try:
    while True:
        ok, img = cap.read()
        if not ok: break

        h_img, w_img = img.shape[:2]

        # ── Processa MediaPipe ─────────────────────────────
        rgb        = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        results    = Hands.process(rgb)
        handPoints = results.multi_hand_landmarks
        mao_det    = handPoints is not None
        pontos     = []

        if handPoints:
            for pts in handPoints:
                for cord in pts.landmark:
                    pontos.append((int(cord.x*w_img), int(cord.y*h_img)))

                if pontos:
                    # Medida INVARIANTE A ROTACAO da mao: para cada dedo,
                    # razao entre (ponta -> pulso) e (junta media -> pulso).
                    # Dedo esticado => ponta mais longe do pulso que a junta.
                    # Funciona com a mao inclinada em qualquer angulo.
                    def _d(i, j):
                        return float(np.hypot(pontos[i][0] - pontos[j][0],
                                              pontos[i][1] - pontos[j][1]))
                    def _cl(x):
                        return min(1.0, max(0.0, x))
                    PIP = {8: 6, 12: 10, 16: 14, 20: 18}   # junta media de cada dedo
                    def _abertura(tip):
                        r = _d(tip, 0) / (_d(PIP[tip], 0) + 1e-6)
                        return _cl((r - 0.70) / 0.45)
                    # Polegar: distancia ponta -> base do mindinho (abducao)
                    pPol = _cl(abs(pontos[17][0] - pontos[4][0]) / 150.0)
                    pcts = [pPol, _abertura(8), _abertura(12),
                            _abertura(16), _abertura(20)]
                    pinos = [6, 7, 8, 9, 10]
                    # Histerese: so abre acima de LIM_ALTO, so fecha abaixo de
                    # LIM_BAIXO. Na zona morta entre os dois, MANTEM o estado.
                    # Isso impede o tremor do MediaPipe de bater abrir/fechar
                    # varias vezes por segundo (causa de stall e engrenagem
                    # espanada).
                    LIM_ALTO, LIM_BAIXO = 0.60, 0.40
                    for i, (pct, pino) in enumerate(zip(pcts, pinos)):
                        DEDOS[i]["pct"] = pct
                        est = DEDOS[i].get("estado", 1)
                        if pct >= LIM_ALTO:
                            est = 1
                        elif pct <= LIM_BAIXO:
                            est = 0
                        DEDOS[i]["estado"] = est
                        mao.abrir_fechar(pino, est)   # so escreve se mudou

        # ── Efeito holograma na imagem da camera ───────────
        holograma(img, pontos, frame_n)

        # ── Monta canvas ───────────────────────────────────
        canvas = np.full((H, W, 3), FUNDO, dtype=np.uint8)
        canvas[0:h_img, 0:w_img] = img
        decorar(canvas)

        # ── Texto com PIL (fonte bonita) ────────────────────
        canvas = desenhar_pil(canvas, DEDOS, fps, mao_det, frame_n)

        # FPS
        agora = time.time()
        fps   = 0.8*fps + 0.2*(1.0/(agora - t_ant + 1e-9))
        t_ant = agora
        frame_n += 1

        cv2.imshow("Mão Robótica | MediaPipe + Arduino", canvas)
        tecla = cv2.waitKey(1) & 0xFF
        if tecla == 27:                       # ESC encerra
            break
        elif tecla in (ord('p'), ord('P')):   # P salva print da tela
            os.makedirs("prints", exist_ok=True)
            nome = time.strftime("prints/interface_%Y%m%d_%H%M%S.png")
            cv2.imwrite(nome, canvas)
            print("Print salvo em:", nome)

finally:
    print("Encerrando...")
    cap.release()
    cv2.destroyAllWindows()
    mao.encerrar()
    print("Encerrado.")
