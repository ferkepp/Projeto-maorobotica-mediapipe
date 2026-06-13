# -*- coding: utf-8 -*-
"""Gera os diagramas (PNG) para a documentacao academica da Mao Robotica."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle, Polygon, Rectangle, Ellipse
import matplotlib.font_manager as fm

plt.rcParams["font.family"] = "DejaVu Sans"

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "diagramas")
os.makedirs(OUT, exist_ok=True)

# Paleta
AZUL      = "#1F4E79"
AZUL_MED  = "#2E75B6"
AZUL_CLARO= "#D6E4F0"
VERDE     = "#2E7D32"
VERDE_CLR = "#C8E6C9"
LARANJA   = "#E69138"
LARANJA_C = "#FCE5CD"
CINZA     = "#5A5A5A"
CINZA_CLR = "#ECECEC"
VERMELHO  = "#C0392B"
ROXO      = "#7E57C2"


def box(ax, x, y, w, h, text, fc=AZUL_CLARO, ec=AZUL, tc="#1A1A1A",
        fs=11, bold=False, rounded=0.04, lw=1.6):
    p = FancyBboxPatch((x, y), w, h,
                       boxstyle=f"round,pad=0.01,rounding_size={rounded}",
                       fc=fc, ec=ec, lw=lw, zorder=2)
    ax.add_patch(p)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=fs, color=tc, fontweight="bold" if bold else "normal",
            zorder=3, wrap=True)


def diamond(ax, cx, cy, w, h, text, fc=LARANJA_C, ec=LARANJA, fs=10):
    pts = [(cx, cy + h / 2), (cx + w / 2, cy), (cx, cy - h / 2), (cx - w / 2, cy)]
    ax.add_patch(Polygon(pts, closed=True, fc=fc, ec=ec, lw=1.6, zorder=2))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fs, zorder=3)


def parallelo(ax, x, y, w, h, text, fc="#E8DAEF", ec=ROXO, fs=10):
    sk = w * 0.14
    pts = [(x + sk, y), (x + w, y), (x + w - sk, y + h), (x, y + h)]
    ax.add_patch(Polygon(pts, closed=True, fc=fc, ec=ec, lw=1.6, zorder=2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, zorder=3)


def arrow(ax, x1, y1, x2, y2, color=CINZA, lw=1.8, style="-|>"):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style,
                 mutation_scale=16, color=color, lw=lw, zorder=1,
                 shrinkA=2, shrinkB=2))


def label_arrow(ax, x, y, text, fs=8.5, color=CINZA):
    ax.text(x, y, text, ha="center", va="center", fontsize=fs, color=color,
            style="italic", zorder=4,
            bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.9))


def fig_setup(w, h):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, h / w * 10)
    ax.axis("off")
    return fig, ax, h / w * 10


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=200, bbox_inches="tight", facecolor="white", pad_inches=0.15)
    plt.close(fig)
    print("OK:", path)


# ============================================================
# 1) ARQUITETURA DO SISTEMA (camadas)
# ============================================================
def d_arquitetura():
    fig, ax, H = fig_setup(8.2, 9.6)
    cx = 4.3
    bw, bh = 6.6, 0.9
    gap = 0.55
    y = H - 1.0
    camadas = [
        ("CAPTURA\nWebcam USB (640x480, 30 fps)", AZUL_CLARO, AZUL),
        ("VISAO COMPUTACIONAL\nOpenCV (frame BGR->RGB)  +  MediaPipe Hands", AZUL_CLARO, AZUL),
        ("EXTRACAO DE DADOS\n21 pontos de referencia (landmarks) por mao", "#DDEBF7", AZUL_MED),
        ("LOGICA DE DECISAO\nCalculo de distancias -> abrir / fechar cada dedo", LARANJA_C, LARANJA),
        ("COMUNICACAO\nPyFirmata  <->  Serial COM3  <->  Arduino UNO (StandardFirmata)", "#E8DAEF", ROXO),
        ("ATUACAO\n5 servomotores SG90 (pinos 6-10)", VERDE_CLR, VERDE),
        ("RESULTADO FISICO\nMao robotica impressa em 3D espelha o gesto", VERDE_CLR, VERDE),
    ]
    centers = []
    for i, (txt, fc, ec) in enumerate(camadas):
        box(ax, cx - bw / 2, y - bh, bw, bh, txt, fc=fc, ec=ec, fs=10.5, bold=True, rounded=0.06)
        centers.append(y - bh / 2)
        if i > 0:
            arrow(ax, cx, prev_y - bh - 0.02, cx, y + 0.02, color=AZUL, lw=2.2)
        prev_y = y
        y -= (bh + gap)
    # caixa de alimentacao lateral
    pw, ph = 2.1, 1.3
    px = cx + bw / 2 + 0.2
    py = centers[5] - ph / 2 + 0.1
    box(ax, px, py, pw, ph, "ALIMENTACAO\nFonte MB-102\n5V / GND comum", fc="#FDECEA", ec=VERMELHO, fs=9, bold=True)
    arrow(ax, px, py + ph / 2, cx + bw / 2, centers[5], color=VERMELHO, lw=2.0)
    ax.set_title("Arquitetura em camadas do sistema da mao robotica",
                 fontsize=13, fontweight="bold", color=AZUL, pad=12)
    save(fig, "arquitetura.png")


# ============================================================
# 2) FLUXOGRAMA - LOOP PRINCIPAL (main.py)
# ============================================================
def d_fluxo_principal():
    fig, ax, H = fig_setup(7.6, 11.2)
    cx = 5
    w = 4.6
    y = H - 0.7
    def step(txt, kind="proc", h=0.75, fc=None, ec=None):
        nonlocal y
        if kind == "term":
            box(ax, cx - w / 2, y - h, w, h, txt, fc=VERDE_CLR, ec=VERDE, fs=10.5, bold=True, rounded=0.35)
        elif kind == "io":
            parallelo(ax, cx - w / 2, y - h, w, h, txt, fs=9.5)
        elif kind == "proc":
            box(ax, cx - w / 2, y - h, w, h, txt, fc=AZUL_CLARO, ec=AZUL, fs=9.5)
        cy = y - h / 2
        y -= (h + 0.5)
        return cy
    def dec(txt, h=1.05, w_=2.6):
        nonlocal y
        cy = y - h / 2
        diamond(ax, cx, cy, w_, h, txt, fs=9)
        y -= (h + 0.5)
        return cy

    ys = []
    ys.append(("t", step("INICIO", "term", 0.6)))
    ys.append(("p", step("Inicializa webcam (CAP_DSHOW)\ne conexao Arduino (COM3)", "proc", 0.8)))
    ys.append(("io", step("Captura frame da camera", "io", 0.7)))
    ys.append(("p", step("Converte BGR->RGB e processa\ncom MediaPipe Hands", "proc", 0.8)))
    d1 = dec("Mao\ndetectada?")
    ys.append(("d", d1))
    ys.append(("p", step("Le os 21 landmarks (x, y)\ne calcula distancias dos dedos", "proc", 0.85)))
    ys.append(("p", step("Para cada dedo: distancia < limiar ?\nfecha (0) senao abre (1)", "proc", 0.85)))
    ys.append(("p", step("Envia angulos calibrados\nvia PyFirmata aos servos", "proc", 0.8)))
    ys.append(("io", step("Desenha landmarks e exibe video", "io", 0.7)))
    d2 = dec("Tecla ESC\npressionada?")
    ys.append(("d", d2))
    yfim = step("FIM (libera camera e Arduino)", "term", 0.6)

    # setas verticais sequenciais
    seq_y = [c for _, c in ys] + [yfim]
    heights = [0.6, 0.8, 0.7, 0.8, 1.05, 0.85, 0.85, 0.8, 0.7, 1.05, 0.6]
    for i in range(len(seq_y) - 1):
        top = seq_y[i] - heights[i] / 2
        bot = seq_y[i + 1] + heights[i + 1] / 2
        arrow(ax, cx, top - 0.01, cx, bot + 0.01)
    # rotulos sim
    label_arrow(ax, cx + 0.35, (d1 - 0.52 + (seq_y[5] + 0.42)) / 2, "Sim")
    label_arrow(ax, cx + 0.35, (d2 - 0.52 + (yfim + 0.3)) / 2, "Sim")
    # nao -> volta (loops para a esquerda)
    xL = cx - w / 2 - 1.0
    # d1 nao -> volta a captura de frame
    cap_y = seq_y[2]
    arrow(ax, cx - 1.3, d1, xL, d1, color=VERMELHO, lw=1.8)
    arrow(ax, xL, d1, xL, cap_y, color=VERMELHO, lw=1.8)
    arrow(ax, xL, cap_y, cx - w / 2, cap_y, color=VERMELHO, lw=1.8)
    label_arrow(ax, cx - 1.7, d1 + 0.22, "Nao", color=VERMELHO)
    # d2 nao -> volta a captura de frame (loop maior)
    xL2 = cx - w / 2 - 1.7
    arrow(ax, cx - 1.3, d2, xL2, d2, color=VERMELHO, lw=1.8)
    arrow(ax, xL2, d2, xL2, cap_y + 0.02, color=VERMELHO, lw=1.8)
    arrow(ax, xL2, cap_y + 0.02, cx - w / 2 - 0.001, cap_y + 0.02, color=VERMELHO, lw=1.8)
    label_arrow(ax, cx - 2.0, d2 + 0.22, "Nao", color=VERMELHO)
    ax.set_title("Fluxograma do laco principal (main.py)",
                 fontsize=13, fontweight="bold", color=AZUL, pad=10)
    save(fig, "fluxo_principal.png")


# ============================================================
# 3) FLUXOGRAMA - CALIBRACAO (teste_sweep.py)
# ============================================================
def d_fluxo_calibracao():
    fig, ax, H = fig_setup(7.6, 10.8)
    cx = 5
    w = 5.0
    y = H - 0.7
    def step(txt, kind="proc", h=0.8):
        nonlocal y
        if kind == "term":
            box(ax, cx - w / 2, y - h, w, h, txt, fc=VERDE_CLR, ec=VERDE, fs=10.5, bold=True, rounded=0.35)
        elif kind == "io":
            parallelo(ax, cx - w / 2, y - h, w, h, txt, fs=9.5)
        else:
            box(ax, cx - w / 2, y - h, w, h, txt, fc=AZUL_CLARO, ec=AZUL, fs=9.5)
        cy = y - h / 2
        y -= (h + 0.5)
        return cy, h
    def dec(txt, h=1.0, w_=2.8):
        nonlocal y
        cy = y - h / 2
        diamond(ax, cx, cy, w_, h, txt, fs=9)
        y -= (h + 0.5)
        return cy, h

    items = []
    items.append(step("INICIO", "term", 0.6))
    items.append(step("Seleciona proximo dedo\n(pinos 6, 7, 8, 9, 10)", "proc", 0.8))
    items.append(step("FASE 1: ajustar angulo com teclado\n(A/D = 10 graus | Z/X = 1 grau)", "proc", 0.85))
    items.append(dec("Dedo totalmente\nFECHADO?", 1.0))
    items.append(step("Salva angulo FECHADO", "proc", 0.65))
    items.append(step("FASE 2: ajustar ate abrir\ntotalmente (mesmas teclas)", "proc", 0.85))
    items.append(dec("Dedo totalmente\nABERTO?", 1.0))
    items.append(step("Salva angulo ABERTO", "proc", 0.65))
    items.append(dec("Todos os 5\ndedos prontos?", 1.0))
    items.append(step("Grava calibracao.txt e atualiza\nangulos em servo_braco3d.py", "io", 0.85))
    items.append(step("FIM", "term", 0.6))

    centers = [c for c, _ in items]
    hs = [h for _, h in items]
    # setas principais (sequencial, exceto loops das decisoes)
    for i in range(len(centers) - 1):
        # pular seta direta apos decisao "fechado/aberto/todos" quando for NAO (tratado a parte)
        arrow(ax, cx, centers[i] - hs[i] / 2 - 0.01, cx, centers[i + 1] + hs[i + 1] / 2 + 0.01)
    # rotulos Sim nas decisoes
    label_arrow(ax, cx + 0.4, (centers[3] - hs[3] / 2 + centers[4] + hs[4] / 2) / 2, "Sim")
    label_arrow(ax, cx + 0.4, (centers[6] - hs[6] / 2 + centers[7] + hs[7] / 2) / 2, "Sim")
    label_arrow(ax, cx + 0.4, (centers[8] - hs[8] / 2 + centers[9] + hs[9] / 2) / 2, "Sim")
    # loops "Nao"
    xR = cx + w / 2 + 0.9
    # fechado? nao -> volta a fase 1
    arrow(ax, cx + 1.45, centers[3], xR, centers[3], color=VERMELHO)
    arrow(ax, xR, centers[3], xR, centers[2], color=VERMELHO)
    arrow(ax, xR, centers[2], cx + w / 2, centers[2], color=VERMELHO)
    label_arrow(ax, cx + 1.9, centers[3] + 0.22, "Nao", color=VERMELHO)
    # aberto? nao -> volta a fase 2
    arrow(ax, cx + 1.45, centers[6], xR, centers[6], color=VERMELHO)
    arrow(ax, xR, centers[6], xR, centers[5], color=VERMELHO)
    arrow(ax, xR, centers[5], cx + w / 2, centers[5], color=VERMELHO)
    label_arrow(ax, cx + 1.9, centers[6] + 0.22, "Nao", color=VERMELHO)
    # todos prontos? nao -> volta a selecionar dedo
    xL = cx - w / 2 - 0.9
    arrow(ax, cx - 1.45, centers[8], xL, centers[8], color=VERMELHO)
    arrow(ax, xL, centers[8], xL, centers[1], color=VERMELHO)
    arrow(ax, xL, centers[1], cx - w / 2, centers[1], color=VERMELHO)
    label_arrow(ax, cx - 2.0, centers[8] + 0.22, "Nao", color=VERMELHO)
    ax.set_title("Fluxograma do processo de calibracao (teste_sweep.py)",
                 fontsize=13, fontweight="bold", color=AZUL, pad=10)
    save(fig, "fluxo_calibracao.png")


# ============================================================
# 4) MAPEAMENTO DOS 21 LANDMARKS -> SERVOS
# ============================================================
def d_landmarks():
    fig, ax = plt.subplots(figsize=(8.6, 7.4))
    ax.set_xlim(0, 1.25)
    ax.set_ylim(0, 1.0)
    ax.axis("off")
    L = {
        0:(0.50,0.06), 1:(0.40,0.16),2:(0.33,0.25),3:(0.27,0.33),4:(0.22,0.40),
        5:(0.46,0.42),6:(0.45,0.58),7:(0.44,0.69),8:(0.43,0.80),
        9:(0.53,0.44),10:(0.53,0.62),11:(0.53,0.75),12:(0.53,0.88),
        13:(0.60,0.42),14:(0.62,0.58),15:(0.63,0.69),16:(0.64,0.79),
        17:(0.66,0.38),18:(0.70,0.50),19:(0.72,0.59),20:(0.74,0.68),
    }
    CONN = [(0,1),(1,2),(2,3),(3,4),(0,5),(5,6),(6,7),(7,8),
            (5,9),(9,10),(10,11),(11,12),(9,13),(13,14),(14,15),(15,16),
            (13,17),(17,18),(18,19),(19,20),(0,17)]
    for a,b in CONN:
        ax.plot([L[a][0],L[b][0]],[L[a][1],L[b][1]], color=AZUL_MED, lw=2.2, zorder=1)
    for i,(x,yy) in L.items():
        tip = i in (4,8,12,16,20)
        ax.add_patch(Circle((x,yy), 0.013 if not tip else 0.019,
                     fc=(LARANJA if tip else "white"), ec=AZUL, lw=1.5, zorder=3))
        ax.text(x, yy, str(i), ha="center", va="center", fontsize=6.2,
                color=("white" if tip else AZUL), zorder=4, fontweight="bold")
    # rotulos das pontas -> dedo -> pino
    tips = {4:("Polegar","pino 6"),8:("Indicador","pino 7"),12:("Medio","pino 8"),
            16:("Anelar","pino 9"),20:("Mindinho","pino 10")}
    for idx,(nome,pino) in tips.items():
        x,yy = L[idx]
        ax.annotate(f"{nome}\n(LM {idx} -> {pino})",
                    xy=(x,yy), xytext=(x+0.16, yy+0.04),
                    fontsize=8.5, color=AZUL, fontweight="bold",
                    ha="left", va="center",
                    arrowprops=dict(arrowstyle="->", color=LARANJA, lw=1.4),
                    bbox=dict(boxstyle="round,pad=0.25", fc=LARANJA_C, ec=LARANJA, lw=1))
    ax.text(0.50, 0.985, "Mapeamento dos 21 landmarks do MediaPipe para os servos",
            ha="center", va="top", fontsize=12.5, fontweight="bold", color=AZUL)
    ax.text(0.02, 0.05, "Pontas (landmarks 4, 8, 12, 16, 20) destacadas em laranja.\n"
            "A distancia entre a ponta e a base de cada dedo define abrir/fechar.",
            fontsize=8.5, color=CINZA, va="center")
    save(fig, "landmarks.png")


# ============================================================
# 5) ESQUEMA DE LIGACAO (wiring)
# ============================================================
def d_esquema():
    fig, ax = plt.subplots(figsize=(10.0, 6.4))
    ax.set_xlim(0, 12.4); ax.set_ylim(0, 8.0); ax.axis("off")
    RED = "#E74C3C"; BLK = "#2C3E50"
    # ---- Arduino (esquerda) ----
    box(ax, 0.3, 2.4, 2.9, 3.0, "ARDUINO UNO\n(StandardFirmata)\n\nUSB -> PC\n(porta COM3)",
        fc="#C9DEC8", ec=VERDE, fs=10, bold=True)
    pinos_y = [5.0, 4.55, 4.10, 3.65, 3.20]
    pinos_n = ["6", "7", "8", "9", "10"]
    for n, yy in zip(pinos_n, pinos_y):
        ax.text(3.25, yy, f"D{n}~", ha="left", va="center", fontsize=8.5, color=VERDE, fontweight="bold")
    ax.text(1.75, 2.65, "GND", ha="center", va="center", fontsize=8.5, color=BLK, fontweight="bold")
    # ---- Fonte (topo) ----
    box(ax, 4.6, 6.6, 2.8, 1.0, "FONTE MB-102\nentrada USB 5V", fc="#FDECEA", ec=VERMELHO, fs=9.5, bold=True)
    # ---- Barramentos verticais (trilhas da protoboard) ----
    rx, bx = 5.6, 6.3          # x das trilhas +5V e GND
    ytop, ybot = 6.3, 1.0
    ax.add_patch(Rectangle((rx, ybot), 0.16, ytop - ybot, fc=RED, ec="none", zorder=2))
    ax.add_patch(Rectangle((bx, ybot), 0.16, ytop - ybot, fc=BLK, ec="none", zorder=2))
    ax.text(rx + 0.08, ytop + 0.18, "+5V", color=RED, fontsize=9, fontweight="bold", ha="center")
    ax.text(bx + 0.08, ytop + 0.18, "GND", color=BLK, fontsize=9, fontweight="bold", ha="center")
    ax.text(5.95, 6.0, "trilhas da\nprotoboard", color=LARANJA, fontsize=8, ha="center", style="italic")
    # fonte -> trilhas
    arrow(ax, 5.4, 6.6, rx + 0.08, 6.3, color=RED, lw=2.2)
    arrow(ax, 6.6, 6.6, bx + 0.08, 6.3, color=BLK, lw=2.2)
    # ---- Servos (direita) ----
    sy = [5.2, 4.35, 3.5, 2.65, 1.8]
    nomes = ["SG90 - Polegar", "SG90 - Indicador", "SG90 - Medio", "SG90 - Anelar", "SG90 - Mindinho"]
    sx, sw, sh = 9.1, 3.0, 0.72
    for i, (yy, nm) in enumerate(zip(sy, nomes)):
        box(ax, sx, yy - sh / 2, sw, sh, nm, fc=AZUL_CLARO, ec=AZUL, fs=9, bold=True)
        ys, yr, yb = yy + 0.18, yy, yy - 0.18   # terminais sinal / +5V / GND
        # sinal laranja: pino Arduino -> servo
        arrow(ax, 3.2, pinos_y[i], sx, ys, color=LARANJA, lw=1.5)
        # +5V: trilha -> servo
        arrow(ax, rx + 0.16, yr, sx, yr, color=RED, lw=1.4)
        # GND: trilha -> servo
        arrow(ax, bx + 0.16, yb, sx, yb, color=BLK, lw=1.4)
    # ---- GND comum Arduino <-> trilha GND ----
    arrow(ax, 1.75, 2.4, 1.75, 1.0, color=BLK, lw=2.2)
    arrow(ax, 1.75, 1.0, bx, 1.0, color=BLK, lw=2.2)
    ax.text(3.6, 0.78, "GND COMUM (obrigatorio)", color=BLK, fontsize=9, fontweight="bold")
    # ---- legenda ----
    ax.add_patch(Rectangle((0.3, 7.2), 0.4, 0.12, fc=LARANJA, ec="none")); ax.text(0.8, 7.26, "sinal (PWM)", fontsize=8.5, va="center", color=CINZA)
    ax.add_patch(Rectangle((2.7, 7.2), 0.4, 0.12, fc=RED, ec="none")); ax.text(3.2, 7.26, "+5V", fontsize=8.5, va="center", color=CINZA)
    ax.add_patch(Rectangle((4.0, 7.2), 0.4, 0.12, fc=BLK, ec="none")); ax.text(4.5, 7.26, "GND", fontsize=8.5, va="center", color=CINZA)
    ax.set_title("Esquema de ligacao: Arduino, fonte MB-102 e 5 servomotores",
                 fontsize=12.5, fontweight="bold", color=AZUL, pad=10)
    save(fig, "esquema_ligacao.png")


# ============================================================
# 6) CASOS DE USO
# ============================================================
def d_casos_uso():
    fig, ax = plt.subplots(figsize=(8.6, 6.0))
    ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.axis("off")
    # ator
    ax.add_patch(Circle((1.1,4.7),0.28, fc="white", ec=AZUL, lw=2))
    ax.plot([1.1,1.1],[4.42,3.5],color=AZUL,lw=2)
    ax.plot([0.7,1.5],[4.1,4.1],color=AZUL,lw=2)
    ax.plot([1.1,0.75],[3.5,2.9],color=AZUL,lw=2)
    ax.plot([1.1,1.45],[3.5,2.9],color=AZUL,lw=2)
    ax.text(1.1,2.6,"Usuario",ha="center",fontsize=10,fontweight="bold",color=AZUL)
    # boundary
    ax.add_patch(FancyBboxPatch((3.0,0.5),6.6,6.0,boxstyle="round,pad=0.02,rounding_size=0.1",
                 fc="#F7FAFD", ec=AZUL, lw=1.6))
    ax.text(6.3,6.2,"Sistema Mao Robotica",ha="center",fontsize=10.5,fontweight="bold",color=AZUL)
    casos = [
        (6.3,5.3,"Posicionar a mao\ndiante da camera"),
        (6.3,4.3,"Espelhar gestos\nna mao robotica"),
        (6.3,3.3,"Calibrar angulos\ndos dedos"),
        (6.3,2.3,"Visualizar video\ncom landmarks"),
        (6.3,1.3,"Iniciar / encerrar\na aplicacao (ESC)"),
    ]
    for x,yy,t in casos:
        ax.add_patch(Ellipse((x,yy),3.4,0.8, fc=AZUL_CLARO, ec=AZUL, lw=1.4))
        ax.text(x,yy,t,ha="center",va="center",fontsize=9)
        ax.plot([1.5,x-1.7],[3.9,yy],color=CINZA,lw=1.1)
    ax.set_title("Diagrama de casos de uso",
                 fontsize=12.5, fontweight="bold", color=AZUL, pad=8)
    save(fig, "casos_uso.png")


# ============================================================
# 7) GRAFICO DE CALIBRACAO
# ============================================================
def d_calibracao_grafico():
    import numpy as np
    fig, ax = plt.subplots(figsize=(8.6, 5.0))
    dedos = ["Polegar\n(pino 6)","Indicador\n(pino 7)","Medio\n(pino 8)","Anelar\n(pino 9)","Mindinho\n(pino 10)"]
    aberto  = [70,90,100,70,60]
    fechado = [0,180,180,180,180]
    x = np.arange(len(dedos)); wdt=0.38
    b1=ax.bar(x-wdt/2, aberto, wdt, label="Aberto", color=AZUL_MED, ec=AZUL)
    b2=ax.bar(x+wdt/2, fechado, wdt, label="Fechado", color=LARANJA, ec="#B5651D")
    ax.bar_label(b1, padding=2, fontsize=9); ax.bar_label(b2, padding=2, fontsize=9)
    ax.set_xticks(x); ax.set_xticklabels(dedos, fontsize=9)
    ax.set_ylabel("Angulo do servo (graus)", fontsize=10)
    ax.set_ylim(0,200)
    ax.set_title("Angulos calibrados por dedo (aberto x fechado)",
                 fontsize=12.5, fontweight="bold", color=AZUL, pad=8)
    ax.legend(fontsize=10, loc="upper left")
    ax.grid(axis="y", ls=":", alpha=0.5)
    for s in ["top","right"]:
        ax.spines[s].set_visible(False)
    save(fig, "calibracao_grafico.png")


if __name__ == "__main__":
    d_arquitetura()
    d_fluxo_principal()
    d_fluxo_calibracao()
    d_landmarks()
    d_esquema()
    d_casos_uso()
    d_calibracao_grafico()
    print("\nTodos os diagramas gerados em:", OUT)
