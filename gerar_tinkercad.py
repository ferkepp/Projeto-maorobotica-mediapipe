# -*- coding: utf-8 -*-
"""Gera um modelo VISUAL no estilo Tinkercad (montagem realista do circuito):
Arduino UNO + protoboard MB-102 + fonte 5V + 5 servos SG90, com fiacao colorida.
Salva diagramas/tinkercad_modelo.png — para inserir na documentacao academica.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle, Rectangle

plt.rcParams["font.family"] = "DejaVu Sans"

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "diagramas")
os.makedirs(OUT, exist_ok=True)

# Paleta (cores realistas dos componentes, como no Tinkercad)
TEAL      = "#0E8C99"   # placa Arduino UNO
TEAL_DK   = "#0A6A74"
HEADER    = "#1A1A1A"   # barras de pinos pretas
GOLD      = "#E8C24A"   # furos / pinos dourados
SERVO     = "#2A7DC4"   # corpo azul do servo SG90
SERVO_DK  = "#16507F"
BB_BODY   = "#FBFBF7"   # protoboard branca
BB_EDGE   = "#C9C9C0"
RED       = "#E23B2E"   # +5V
BLACK     = "#2C3E50"   # GND
ORANGE    = "#F08A24"   # sinal PWM
BROWN     = "#6B4423"   # GND do servo
AZUL      = "#1F4E79"
CINZA     = "#5A5A5A"


def wire(ax, p0, p1, color, lw=2.6, rad=0.25, z=2):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-", color=color, lw=lw,
                 connectionstyle=f"arc3,rad={rad}", zorder=z,
                 capstyle="round", joinstyle="round"))


def servo(ax, x, y, label):
    """Servo SG90 azul com abas, engrenagem e braco (horn) branco. Cabo de 3 fios sai a esquerda."""
    bw, bh = 1.55, 0.92
    tab = 0.30
    # abas de fixacao
    ax.add_patch(Rectangle((x - tab, y + bh * 0.30), bw + 2 * tab, 0.16,
                 fc=SERVO_DK, ec=SERVO_DK, lw=0, zorder=4))
    # corpo
    ax.add_patch(FancyBboxPatch((x, y), bw, bh,
                 boxstyle="round,pad=0.005,rounding_size=0.05",
                 fc=SERVO, ec=SERVO_DK, lw=1.5, zorder=5))
    # topo (engrenagem + horn)
    hubx = x + bw * 0.72
    ax.add_patch(Circle((hubx, y + bh), 0.17, fc="#AEB9C4", ec=SERVO_DK, lw=1.2, zorder=6))
    ax.add_patch(Rectangle((hubx - 0.045, y + bh), 0.09, 0.42, fc="white", ec="#9AA4AD", lw=0.8, zorder=6))
    ax.add_patch(Circle((hubx, y + bh + 0.42), 0.07, fc="white", ec="#9AA4AD", lw=0.8, zorder=6))
    # rotulos
    ax.text(x + bw * 0.40, y + bh * 0.58, "SG90", ha="center", va="center",
            fontsize=8, color="white", fontweight="bold", zorder=7)
    ax.text(x + bw / 2, y - 0.24, label, ha="center", va="center",
            fontsize=8.5, color=AZUL, fontweight="bold", zorder=7)
    # conector de 3 pinos (cabo sai a esquerda)
    cy = y + bh / 2
    for i, c in enumerate((ORANGE, RED, BROWN)):
        yy = cy + 0.18 - i * 0.18
        ax.add_patch(Rectangle((x - 0.16, yy - 0.03), 0.16, 0.06, fc=c, ec="none", zorder=6))
    return {
        "sinal": (x - 0.16, cy + 0.18),
        "v5":    (x - 0.16, cy),
        "gnd":   (x - 0.16, cy - 0.18),
    }


def breadboard(ax, x, y, w, h):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.004,rounding_size=0.05",
                 fc=BB_BODY, ec=BB_EDGE, lw=1.4, zorder=2))
    # trilhas de alimentacao (superior +/-, inferior +/-)
    rails = [(y + h - 0.22, RED, "+"), (y + h - 0.42, BLACK, "−"),
             (y + 0.42, RED, "+"), (y + 0.22, BLACK, "−")]
    for ry, col, sig in rails:
        ax.plot([x + 0.3, x + w - 0.3], [ry, ry], color=col, lw=1.6, zorder=3)
        ax.text(x + 0.16, ry, sig, color=col, fontsize=9, ha="center", va="center", fontweight="bold", zorder=3)
        ax.text(x + w - 0.14, ry, sig, color=col, fontsize=9, ha="center", va="center", fontweight="bold", zorder=3)
    # campo de furos (representacao)
    import numpy as np
    xs = np.linspace(x + 0.5, x + w - 0.5, 28)
    for gy in [y + h / 2 + 0.12, y + h / 2 - 0.12]:
        for gx in xs:
            ax.add_patch(Circle((gx, gy), 0.022, fc="#D9D9D2", ec="none", zorder=3))
    ax.text(x + w / 2, y + h + 0.16, "Protoboard MB-102", ha="center", va="bottom",
            fontsize=8.5, color=CINZA, style="italic", zorder=3)
    # pontos das trilhas (entrada de jumpers) — retorna y das trilhas superiores
    return {
        "vcc_top": y + h - 0.22,   # trilha +5V superior
        "gnd_top": y + h - 0.42,   # trilha GND superior
        "x0": x + 0.3, "x1": x + w - 0.3,
    }


def arduino(ax, x, y, w, h):
    # placa
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.004,rounding_size=0.06",
                 fc=TEAL, ec=TEAL_DK, lw=1.6, zorder=2))
    # conector USB (esquerda, saindo da placa)
    ax.add_patch(Rectangle((x - 0.35, y + h - 1.05), 0.5, 0.55, fc="#B8C0C6", ec="#7A8189", lw=1.2, zorder=3))
    ax.text(x - 0.10, y + h - 0.78, "USB", fontsize=6.5, ha="center", va="center", color="#37474F", rotation=90, zorder=4)
    # jack de energia (esquerda baixo)
    ax.add_patch(Rectangle((x - 0.30, y + 0.45), 0.45, 0.5, fc="#1A1A1A", ec="#000", lw=1, zorder=3))
    # chip ATmega
    ax.add_patch(Rectangle((x + w * 0.30, y + h * 0.34), w * 0.34, h * 0.16, fc="#222", ec="#000", lw=1, zorder=3))
    ax.text(x + w * 0.47, y + h * 0.42, "ATmega328P", fontsize=6.5, ha="center", va="center", color="#DDD", zorder=4)
    # silk
    ax.text(x + w * 0.5, y + h * 0.62, "ARDUINO  UNO", fontsize=10.5, ha="center", va="center",
            color="white", fontweight="bold", zorder=4)
    # barra de pinos digitais (topo)
    hx, hw = x + w * 0.18, w * 0.74
    ax.add_patch(Rectangle((hx, y + h - 0.16), hw, 0.16, fc=HEADER, ec="none", zorder=3))
    # pinos D6..D10 marcados
    npin = 14
    xs = [hx + 0.12 + i * (hw - 0.24) / (npin - 1) for i in range(npin)]
    for px in xs:
        ax.add_patch(Rectangle((px - 0.025, y + h - 0.14), 0.05, 0.12, fc=GOLD, ec="none", zorder=4))
    dig = {}
    for d, idx in [(6, 6), (7, 7), (8, 8), (9, 9), (10, 10)]:
        px = xs[idx]
        ax.text(px, y + h + 0.10, f"D{d}", fontsize=7, ha="center", va="bottom",
                color="white", fontweight="bold", zorder=4)
        dig[d] = (px, y + h)
    ax.text(xs[0], y + h + 0.10, "0", fontsize=6, ha="center", va="bottom", color="#CFE8EC", zorder=4)
    ax.text(xs[-1], y + h + 0.10, "13", fontsize=6, ha="center", va="bottom", color="#CFE8EC", zorder=4)
    ax.text(x + w * 0.5, y + h + 0.34, "PINOS DIGITAIS (PWM ~)", fontsize=7, ha="center",
            color=CINZA, style="italic", zorder=4)
    # barra de alimentacao (base) com 5V e GND
    ax.add_patch(Rectangle((hx, y), hw, 0.16, fc=HEADER, ec="none", zorder=3))
    p5 = hx + hw * 0.42
    pg = hx + hw * 0.55
    for px, lab, col in [(p5, "5V", RED), (pg, "GND", BLACK)]:
        ax.add_patch(Rectangle((px - 0.025, y + 0.02), 0.05, 0.12, fc=GOLD, ec="none", zorder=4))
        ax.text(px, y - 0.12, lab, fontsize=7, ha="center", va="top", color="white", fontweight="bold", zorder=4)
    ax.text(x + w * 0.5, y - 0.36, "POWER", fontsize=7, ha="center", color=CINZA, style="italic", zorder=4)
    return {"dig": dig, "v5": (p5, y), "gnd": (pg, y)}


def main():
    fig, ax = plt.subplots(figsize=(11.2, 8.2))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 9)
    ax.axis("off")
    # fundo (workplane claro estilo Tinkercad)
    ax.add_patch(Rectangle((0, 0), 14, 9, fc="#F2F5F7", ec="none", zorder=0))

    # ---- componentes ----
    bb = breadboard(ax, 0.6, 6.7, 6.6, 1.7)
    ard = arduino(ax, 1.0, 1.5, 5.0, 3.7)

    # fonte externa 5V
    fx, fy, fw, fh = 7.7, 6.9, 1.9, 1.25
    ax.add_patch(FancyBboxPatch((fx, fy), fw, fh, boxstyle="round,pad=0.01,rounding_size=0.06",
                 fc="#FDE7E4", ec=RED, lw=1.6, zorder=3))
    ax.text(fx + fw / 2, fy + fh * 0.62, "FONTE", ha="center", fontsize=9, color=RED, fontweight="bold", zorder=4)
    ax.text(fx + fw / 2, fy + fh * 0.34, "5V externa", ha="center", fontsize=8, color=CINZA, zorder=4)

    # 5 servos a direita
    nomes = ["Polegar (D6)", "Indicador (D7)", "Medio (D8)", "Anelar (D9)", "Mindinho (D10)"]
    sx = 11.4
    sy0, dsy = 0.75, 1.62
    sy_top = sy0 + 4 * dsy          # Polegar (D6) no topo, Mindinho (D10) embaixo
    servos = []
    for i, nm in enumerate(nomes):
        servos.append(servo(ax, sx, sy_top - i * dsy, nm))

    # ---- fiacao ----
    # fonte -> trilhas da protoboard
    wire(ax, (fx, fy + fh * 0.6), (bb["x1"], bb["vcc_top"]), RED, lw=2.8, rad=-0.15)
    wire(ax, (fx, fy + fh * 0.35), (bb["x1"], bb["gnd_top"]), BLACK, lw=2.8, rad=-0.2)
    # Arduino 5V/GND -> trilhas (terra comum)
    wire(ax, ard["v5"], (bb["x0"] + 1.4, bb["vcc_top"]), RED, lw=2.4, rad=0.35)
    wire(ax, ard["gnd"], (bb["x0"] + 0.6, bb["gnd_top"]), BLACK, lw=2.4, rad=0.45)

    # para cada servo: sinal (laranja) do pino digital; +5V (vermelho) e GND (preto) das trilhas
    dpins = [6, 7, 8, 9, 10]
    for i, term in enumerate(servos):
        # sinal: pino Di -> servo
        wire(ax, ard["dig"][dpins[i]], term["sinal"], ORANGE, lw=2.2, rad=0.18 + i * 0.04)
        # +5V: trilha -> servo
        wire(ax, (bb["x1"], bb["vcc_top"]), term["v5"], RED, lw=2.0, rad=0.12 - i * 0.05)
        # GND: trilha -> servo
        wire(ax, (bb["x1"], bb["gnd_top"]), term["gnd"], BLACK, lw=2.0, rad=0.18 - i * 0.05)

    # ---- legenda ----
    lx, ly = 0.6, 0.55
    items = [("Sinal PWM (pino digital)", ORANGE), ("+5V (alimentacao)", RED), ("GND / terra comum", BLACK)]
    for i, (txt, col) in enumerate(items):
        ax.add_patch(Rectangle((lx + i * 3.7, ly), 0.45, 0.13, fc=col, ec="none", zorder=4))
        ax.text(lx + i * 3.7 + 0.6, ly + 0.06, txt, fontsize=8.5, va="center", color=CINZA, zorder=4)

    ax.set_title("Modelo virtual do circuito montado no Tinkercad",
                 fontsize=13.5, fontweight="bold", color=AZUL, pad=12)
    path = os.path.join(OUT, "tinkercad_modelo.png")
    fig.savefig(path, dpi=200, bbox_inches="tight", facecolor="white", pad_inches=0.15)
    plt.close(fig)
    print("OK:", path)


if __name__ == "__main__":
    main()
