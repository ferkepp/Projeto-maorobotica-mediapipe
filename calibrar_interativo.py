"""
Calibracao interativa — ajusta os angulos de ABERTO e FECHADO
de cada dedo em tempo real, direto no servo.

Teclas:
  + ou D ou seta direita  : +1 grau
  - ou A ou seta esquerda : -1 grau
  ] ou W ou seta cima     : +10 graus
  [ ou S ou seta baixo    : -10 graus
  ENTER                   : confirma e vai pro proximo
  R                       : resetar para o angulo atual salvo
  ESC                     : PARADA DE EMERGENCIA (relaxa os servos e sai)
"""

from pyfirmata import Arduino, SERVO, INPUT
import time
import msvcrt
import os
import sys

def parada_emergencia(brd, pinos_lista):
    """Corta o sinal PWM de todos os servos (relaxam e param) e encerra."""
    try:
        for p in pinos_lista:
            brd.digital[p].mode = INPUT      # detach do servo -> para de acionar
    except Exception:
        pass
    os.system('cls')
    print("\n  ============================================")
    print("  >>> PARADA DE EMERGENCIA ATIVADA <<<")
    print("  Todos os servos foram relaxados (sinal cortado).")
    print("  DESLIGUE a fonte dos servos para garantir.")
    print("  ============================================\n")
    try:
        brd.exit()
    except Exception:
        pass
    sys.exit(0)

# ── Conexao ──────────────────────────────────────────────────
print("Conectando ao Arduino...")
board = Arduino('COM3')
time.sleep(2)
print("Conectado!\n")

pinos = [6,          7,           8,       9,        10        ]
nomes = ["Polegar",  "Indicador", "Medio", "Anelar", "Mindinho"]

for p in pinos:
    board.digital[p].mode = SERVO

# Angulos iniciais — IGUAIS aos que o abrir.py usa, para baterem com os
# bracos (horns) ja indexados na posicao aberta. O "fechado" comeca tambem
# na posicao aberta (segura) e o usuario aumenta gradualmente ate fechar.
aberto  = [70, 10, 10, 10, 10]
fechado = [70, 10, 10, 10, 10]

# ── Helpers ───────────────────────────────────────────────────
def mover(pino, angulo):
    # Trava de seguranca 10-170: nunca chega nos extremos 0/180 que travam
    # o servo (stall) e espanam a engrenagem.
    angulo = max(10, min(170, angulo))
    board.digital[pino].write(angulo)
    time.sleep(0.05)
    return angulo

def barra(angulo, largura=36):
    p = int((angulo / 180) * largura)
    return "[" + "█" * p + "░" * (largura - p) + f"] {angulo:3d}°"

def tela(nome, pino, angulo, modo, outro_angulo, outro_modo):
    os.system('cls')
    print("╔══════════════════════════════════════════════════╗")
    print("║      CALIBRACAO INTERATIVA — MAO ROBOTICA        ║")
    print("╠══════════════════════════════════════════════════╣")
    print(f"║  Dedo   : {nome:<39}║")
    print(f"║  Pino   : D{pino:<38}║")
    print("╠══════════════════════════════════════════════════╣")
    print(f"║  Calibrando : {modo.upper():<34}║")
    print(f"║  {barra(angulo):<48}║")
    print("║                                                  ║")
    print(f"║  0°{'':>14}90°{'':>14}180°          ║")
    print("╠══════════════════════════════════════════════════╣")
    print(f"║  {outro_modo} ja salvo: {outro_angulo}°{'':<33}║")
    print("╠══════════════════════════════════════════════════╣")
    print("║  +  /  D  / seta dir : +1 grau                  ║")
    print("║  -  /  A  / seta esq : -1 grau                  ║")
    print("║  ]  /  W  / seta cima: +10 graus                ║")
    print("║  [  /  S  / seta baixo: -10 graus               ║")
    print("║  R          : resetar para valor inicial         ║")
    print("║  ENTER      : confirmar e proximo dedo           ║")
    print("║  ESC        : PARADA DE EMERGENCIA (para tudo)    ║")
    print("╚══════════════════════════════════════════════════╝")

def calibrar(i, pino, nome, modo, angulo_inicial, outro_angulo, outro_modo):
    angulo = angulo_inicial
    mover(pino, angulo)

    while True:
        tela(nome, pino, angulo, modo, outro_angulo, outro_modo)
        tecla = msvcrt.getch()

        if tecla == b'\x1b':           # ESC = parada de emergencia
            parada_emergencia(board, pinos)
        elif tecla == b'\xe0':         # setas
            tecla2 = msvcrt.getch()
            if tecla2 == b'M':         # seta direita
                angulo = mover(pino, angulo + 1)
            elif tecla2 == b'K':       # seta esquerda
                angulo = mover(pino, angulo - 1)
            elif tecla2 == b'H':       # seta cima
                angulo = mover(pino, angulo + 10)
            elif tecla2 == b'P':       # seta baixo
                angulo = mover(pino, angulo - 10)
        elif tecla in (b'+', b'd', b'D'):
            angulo = mover(pino, angulo + 1)
        elif tecla in (b'-', b'a', b'A'):
            angulo = mover(pino, angulo - 1)
        elif tecla in (b']', b'w', b'W'):
            angulo = mover(pino, angulo + 10)
        elif tecla in (b'[', b's', b'S'):
            angulo = mover(pino, angulo - 10)
        elif tecla in (b'r', b'R'):
            angulo = mover(pino, angulo_inicial)
        elif tecla in (b'\r', b'\n'):
            return angulo

# ── ETAPA 1: CALIBRACAO ABERTO (primeiro, posicao segura) ─────
os.system('cls')
print("╔══════════════════════════════════════════════════╗")
print("║         ETAPA 1 — POSICAO ABERTO                 ║")
print("║                                                  ║")
print("║  Ajuste cada dedo ate abrir completamente.       ║")
print("║  Use + / - para ajuste fino, ] / [ para rapido. ║")
print("║  Pressione qualquer tecla para comecar...        ║")
print("╚══════════════════════════════════════════════════╝")
msvcrt.getch()

for i, (pino, nome) in enumerate(zip(pinos, nomes)):
    aberto[i] = calibrar(i, pino, nome,
                         modo="ABERTO",
                         angulo_inicial=aberto[i],
                         outro_angulo=fechado[i],
                         outro_modo="Fechado")

# ── ETAPA 2: CALIBRACAO FECHADO (depois) ──────────────────────
os.system('cls')
print("╔══════════════════════════════════════════════════╗")
print("║         ETAPA 2 — POSICAO FECHADO                ║")
print("║                                                  ║")
print("║  Ajuste ate o dedo FECHAR — SEM forcar.          ║")
print("║  Se o servo comecar a CHIAR/ZUMBIR, ele esta     ║")
print("║  travando: VOLTE o angulo imediatamente!         ║")
print("║  Pressione qualquer tecla para comecar...        ║")
print("╚══════════════════════════════════════════════════╝")
msvcrt.getch()

for i, (pino, nome) in enumerate(zip(pinos, nomes)):
    fechado[i] = calibrar(i, pino, nome,
                          modo="FECHADO",
                          angulo_inicial=aberto[i],   # comeca no ABERTO (seguro)
                          outro_angulo=aberto[i],
                          outro_modo="Aberto")

# ── RESULTADO ─────────────────────────────────────────────────
os.system('cls')
print("╔══════════════════════════════════════════════════╗")
print("║           CALIBRACAO CONCLUIDA! ✅               ║")
print("╠══════════════════════════════════════════════════╣")
print(f"║  {'Dedo':<12} {'Pino':<6} {'Aberto':>8} {'Fechado':>9}   ║")
print("╠══════════════════════════════════════════════════╣")
for i, (pino, nome) in enumerate(zip(pinos, nomes)):
    print(f"║  {nome:<12} D{pino:<5} {aberto[i]:>6}°  {fechado[i]:>7}°      ║")
print("╚══════════════════════════════════════════════════╝")

# Salva calibracao.txt
with open("calibracao.txt", "w") as f:
    f.write("pino,nome,aberto,fechado\n")
    for i, (pino, nome) in enumerate(zip(pinos, nomes)):
        f.write(f"{pino},{nome},{aberto[i]},{fechado[i]}\n")
print("\n  Salvo em calibracao.txt")

# Atualiza servo_braco3d.py
novo_abrir_fechar = f"""def abrir_fechar(pin, on_off):
    # Angulos calibrados fisicamente
    angulos_aberto  = {{{', '.join(f'{p}: {a}' for p, a in zip(pinos, aberto))}}}
    angulos_fechado = {{{', '.join(f'{p}: {f}' for p, f in zip(pinos, fechado))}}}
    if on_off == 1:
        rotateServo(pin, angulos_aberto[pin])
    elif on_off == 0:
        rotateServo(pin, angulos_fechado[pin])
"""

with open("servo_braco3d.py", "r") as f:
    conteudo = f.read()

inicio = conteudo.find("def abrir_fechar")
fim    = conteudo.find("\ndef ", inicio + 1)
if fim == -1:
    fim = len(conteudo)

with open("servo_braco3d.py", "w") as f:
    f.write(conteudo[:inicio] + novo_abrir_fechar + conteudo[fim:])

print("  servo_braco3d.py atualizado automaticamente!")
print("\n  Pressione qualquer tecla para sair...")
msvcrt.getch()
board.exit()
