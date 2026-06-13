# -*- coding: utf-8 -*-
"""Preenche o template de banner UNIFASIPE com o conteudo real do projeto
'Mao Robotica Controlada por MediaPipe', preservando exatamente a formatacao
(fontes, tamanhos, cores, posicoes) do modelo. Insere diagramas do projeto.
"""
import copy
from pptx import Presentation
from pptx.util import Cm
from pptx.oxml.ns import qn
from pptx.enum.text import MSO_ANCHOR

SRC = "C:/Users/USER/Downloads/modelo_banner.pptx"
OUT = "C:/Users/USER/Desktop/Projeto braco robotica/mao-robotica-mediapipe/Banner_Mao_Robotica.pptx"
DIAG = "C:/Users/USER/Desktop/Projeto braco robotica/mao-robotica-mediapipe/diagramas"

prs = Presentation(SRC)
slide = prs.slides[0]
shapes = {sh.shape_id: sh for sh in slide.shapes}

ALIGN = {"just": "just", "ctr": "ctr", "l": "l", "r": "r"}


def fill(shape_id, items):
    """items: lista de str OU dict{text, size?, bold?, align?}.
    Reaproveita o <a:p> (pPr) e o primeiro <a:r> (rPr) do template como modelo,
    substituindo apenas o texto e, quando indicado, tamanho/negrito/alinhamento."""
    sh = shapes[shape_id]
    txBody = sh.text_frame._txBody
    ps = txBody.findall(qn("a:p"))
    template_p = copy.deepcopy(ps[0])
    # remove todos os <a:p> existentes
    for p in ps:
        txBody.remove(p)

    for item in items:
        if isinstance(item, dict):
            text = item["text"]
            size = item.get("size")
            bold = item.get("bold")
            align = item.get("align")
        else:
            text, size, bold, align = item, None, None, None

        new_p = copy.deepcopy(template_p)
        # alinhamento
        if align is not None:
            pPr = new_p.find(qn("a:pPr"))
            if pPr is None:
                pPr = new_p.makeelement(qn("a:pPr"), {})
                new_p.insert(0, pPr)
            pPr.set("algn", ALIGN[align])
        # mantem apenas o primeiro run; remove demais runs e quebras
        runs = new_p.findall(qn("a:r"))
        for r in runs[1:]:
            new_p.remove(r)
        for br in new_p.findall(qn("a:br")):
            new_p.remove(br)
        run = runs[0]
        rPr = run.find(qn("a:rPr"))
        if size is not None and rPr is not None:
            rPr.set("sz", str(int(size * 100)))
        if bold is not None and rPr is not None:
            rPr.set("b", "1" if bold else "0")
        # define texto
        t = run.find(qn("a:t"))
        if t is None:
            t = run.makeelement(qn("a:t"), {})
            run.append(t)
        t.text = text
        txBody.append(new_p)


# ---------------- CONTEUDO ----------------
TITULO = "MÃO ROBÓTICA CONTROLADA POR VISÃO COMPUTACIONAL COM MEDIAPIPE"

AUTORES = [
    {"text": "BORSATTO, Joshua(1); [Orientador(a)](2); [Professor(a) da Disciplina](3)", "size": 40, "bold": True},
    {"text": "1 – Identificação do(a) aluno(a).", "size": 30, "bold": False},
    {"text": "2 – Identificação do(a) Professor(a) orientador(a).", "size": 30, "bold": False},
    {"text": "3 – Identificação do(a) Professor(a) da disciplina.", "size": 30, "bold": False},
]

RESUMO = [
    "Este trabalho apresenta o desenvolvimento de uma mão robótica controlada em tempo real por visão computacional. Uma webcam captura os movimentos da mão do operador, interpretados pela biblioteca MediaPipe Hands por meio do rastreamento de 21 pontos de referência (landmarks). Os ângulos de flexão de cada dedo são calculados em Python com o OpenCV e convertidos em comandos enviados, via protocolo Firmata, a um Arduino UNO que aciona cinco servomotores SG90. Os atuadores tracionam tendões de nylon que flexionam os dedos de uma estrutura impressa em 3D, espelhando os gestos do usuário. O protótipo demonstrou espelhamento fluido e de baixo custo, evidenciando o potencial da integração entre visão computacional e robótica.",
    "Palavras-chave: Visão Computacional; Robótica; MediaPipe; Arduino; Impressão 3D.",
]

ABSTRACT = [
    "This work presents the development of a robotic hand controlled in real time by computer vision. A webcam captures the movements of the operator's hand, which are interpreted by the MediaPipe Hands library through the tracking of 21 reference points (landmarks). The flexion angles of each finger are computed in Python with the support of OpenCV and converted into commands sent, through the Firmata protocol, to an Arduino UNO that drives five SG90 servomotors. The actuators pull nylon tendons that move the fingers of a 3D-printed structure, making the robotic hand mirror the user's gestures. The prototype demonstrated fluid, low-cost mirroring, highlighting the potential of integrating computer vision and robotics for human-machine interfaces.",
    "Keywords: Computer Vision; Robotics; MediaPipe; Arduino; 3D Printing.",
]

INTRODUCAO = [
    "A interação entre seres humanos e máquinas tem evoluído de interfaces físicas, como teclados e botões, para formas mais naturais baseadas em gestos. Nesse contexto, a visão computacional permite que sistemas reconheçam e interpretem movimentos do corpo humano a partir de imagens, sem sensores acoplados ao usuário. Este projeto une essa tecnologia à robótica e à impressão 3D para construir uma mão robótica de baixo custo capaz de reproduzir, em tempo real, os movimentos da mão de um operador captados por uma webcam. Além de demonstrar conceitos de teleoperação, a proposta tem aplicações potenciais em próteses, reabilitação e ambientes de risco.",
]

OBJETIVOS = [
    "Desenvolver uma mão robótica impressa em 3D capaz de reproduzir, em tempo real, os movimentos da mão de um operador captados por uma webcam, integrando visão computacional (MediaPipe), Python/OpenCV e o microcontrolador Arduino UNO no acionamento dos servomotores.",
]

METODOS = [
    "O sistema foi estruturado em quatro camadas integradas. Na camada de aquisição, uma webcam captura o vídeo da mão do operador. Na camada de processamento, o MediaPipe Hands identifica 21 landmarks e, em Python, calculam-se os ângulos de flexão de cada dedo, normalizados por uma rotina de calibração. Na camada de comunicação, os valores são enviados ao Arduino UNO via protocolo Firmata, com a biblioteca PyFirmata. Na camada de atuação, cinco servomotores SG90 — ligados às portas digitais D6 (polegar), D7 (indicador), D8 (médio), D9 (anelar) e D10 (mínimo) — tracionam tendões de nylon que flexionam os dedos da estrutura impressa em 3D. Os servos são alimentados por fonte externa de 5 V com terra (GND) comum ao Arduino. As figuras a seguir apresentam a arquitetura do sistema e o esquema de ligação eletrônica.",
]

CONSIDERACOES = [
    "O protótipo desenvolvido alcançou o objetivo proposto, reproduzindo de forma fluida e em tempo real os movimentos da mão do operador. Verificou-se que a etapa de calibração é essencial para a precisão do espelhamento, compensando variações de iluminação e de distância em relação à câmera. A solução mostrou-se de baixo custo e de fácil replicação, com componentes acessíveis e software livre. Como trabalhos futuros, propõem-se o reconhecimento de gestos específicos, a realimentação tátil, o rastreamento simultâneo das duas mãos e a substituição dos servos por atuadores de maior torque, ampliando aplicações em próteses e teleoperação.",
]

REFS_ESQ = [
    "ARDUINO. Arduino UNO Rev3: technical specifications. Disponível em: https://docs.arduino.cc. Acesso em: 2026.",
    "BRADSKI, G.; KAEHLER, A. Learning OpenCV: computer vision with the OpenCV library. Sebastopol: O'Reilly Media, 2008.",
    "GOOGLE. MediaPipe Hands: on-device real-time hand tracking. Disponível em: https://developers.google.com/mediapipe. Acesso em: 2026.",
    "OPENCV. OpenCV: open source computer vision library — documentation. Disponível em: https://docs.opencv.org. Acesso em: 2026.",
]

REFS_DIR = [
    "PYTHON SOFTWARE FOUNDATION. The Python language reference, version 3.9. Disponível em: https://docs.python.org. Acesso em: 2026.",
    "PYFIRMATA. pyFirmata: Python interface for the Firmata protocol. Disponível em: https://pypi.org/project/pyFirmata. Acesso em: 2026.",
    "SZELISKI, R. Computer vision: algorithms and applications. 2. ed. Cham: Springer, 2022.",
    "ZHANG, F. et al. MediaPipe Hands: on-device real-time hand tracking. arXiv:2006.10214, 2020.",
]

# ---------------- APLICA ----------------
fill(236, [{"text": TITULO, "align": "ctr"}])
fill(237, AUTORES)
fill(252, RESUMO)
fill(258, ABSTRACT)
fill(265, INTRODUCAO)
fill(248, OBJETIVOS)
fill(249, METODOS)
fill(250, CONSIDERACOES)
fill(251, REFS_ESQ)
fill(266, REFS_DIR)

# ---------------- ANCORAGEM SUPERIOR DO TEXTO ----------------
# As caixas do template usam ancoragem vertical "ao centro"; em caixas grandes
# (ex.: MATERIAIS E METODOS) o texto flutua no meio e colide com as figuras.
# Ancorar no topo deixa o texto logo abaixo do cabecalho, com visual uniforme.
for sid in [252, 258, 265, 248, 249, 250]:
    shapes[sid].text_frame.vertical_anchor = MSO_ANCHOR.TOP

# ---------------- FIGURAS (caixa MATERIAIS E METODOS: x33.9 y36.9 w45.3 h49.5) ----------------
# Texto ancorado no topo termina ~y51.
# Imagem-heroi: interface de visao computacional em execucao (chamativa, no topo).
# Abaixo, os 2 diagramas tecnicos menores (arquitetura + esquema de ligacao).
BOX_CX = 56.55   # centro horizontal da caixa de metodos

# Interface (HERO) — 940x480 -> ratio 1.958
itf_w = 38.0
itf_h = itf_w * (480 / 940)                  # ~19.4
slide.shapes.add_picture(f"{DIAG}/interface_demo.png",
                         Cm(BOX_CX - itf_w / 2), Cm(52.3), Cm(itf_w), Cm(itf_h))

# Linha de baixo: arquitetura (portrait 1334x1598) + esquema (landscape 1610x1100)
ROW2_Y = 72.4
arq_h = 13.2
arq_w = arq_h * (1334 / 1598)                # ~11.0
esq_h = 13.0
esq_w = esq_h * (1610 / 1100)                # ~19.0
gap = 1.6
x0 = BOX_CX - (arq_w + gap + esq_w) / 2
slide.shapes.add_picture(f"{DIAG}/arquitetura.png",
                         Cm(x0), Cm(ROW2_Y), Cm(arq_w), Cm(arq_h))
slide.shapes.add_picture(f"{DIAG}/esquema_ligacao.png",
                         Cm(x0 + arq_w + gap), Cm(ROW2_Y + (arq_h - esq_h) / 2),
                         Cm(esq_w), Cm(esq_h))

prs.save(OUT)
print("Banner salvo em:", OUT)
