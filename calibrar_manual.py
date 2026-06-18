"""
CALIBRACAO MANUAL — robusta, um servo de cada vez.

Por que e diferente:
- Energiza SO o servo que voce esta calibrando; os outros ficam RELAXADOS
  (sem sinal). Isso reduz muito o consumo de corrente e a chance de queda de
  tensao (que faz varios servos enlouquecerem ao mesmo tempo).
- Drena o buffer serial (Iterator) para a comunicacao nao travar.
- Voce posiciona cada dedo onde quiser e define ABERTO / FECHADO.
- Salva direto no calibracao.txt, que o servo_braco3d.py le sozinho.

TECLAS:
  1 2 3 4 5  -> escolhe o dedo (1=Polegar 2=Indicador 3=Medio 4=Anelar 5=Mindinho)
  + / -      -> ajusta 1 grau        (setas esq/dir tambem)
  ] / [      -> ajusta 10 graus      (setas cima/baixo tambem)
  A          -> grava ABERTO  = angulo atual do dedo selecionado
  F          -> grava FECHADO = angulo atual do dedo selecionado
  T          -> testa o ciclo (abre -> fecha -> abre) do dedo atual
  S          -> SALVA tudo no calibracao.txt
  ESC        -> relaxa TODOS os servos e sai
"""
from pyfirmata import Arduino, SERVO, INPUT, util
import time
import os
import csv
import msvcrt

SERVO_MIN, SERVO_MAX = 10, 170
PINOS = [6, 7, 8, 9, 10]
NOMES = ["Polegar", "Indicador", "Medio", "Anelar", "Mindinho"]

# ── Porta (autodetecta) ──────────────────────────────────────
porta = "COM3"
try:
    from serial.tools import list_ports
    _nomes = [p.device for p in list_ports.comports()]
    if "COM3" not in _nomes and _nomes:
        porta = _nomes[0]
except Exception:
    pass

print(f"Conectando em {porta}...")
board = Arduino(porta)
time.sleep(2)
_it = util.Iterator(board)
_it.start()
time.sleep(0.2)
print("Conectado!\n")

# Comeca com TODOS relaxados (sem sinal) — seguro
for p in PINOS:
    board.digital[p].mode = INPUT

# ── Carrega calibracao existente (se houver) ─────────────────
aberto = {p: 60 for p in PINOS}
fechado = {p: 60 for p in PINOS}
if os.path.exists("calibracao.txt"):
    try:
        with open("calibracao.txt", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                p = int(row["pino"])
                aberto[p] = int(row["aberto"])
                fechado[p] = int(row["fechado"])
    except Exception:
        pass

idx = 0
ang = 60

def clamp(a):
    return max(SERVO_MIN, min(SERVO_MAX, a))

def energizar(pino):
    """Deixa SO o pino dado em SERVO; todos os outros relaxados (INPUT)."""
    for p in PINOS:
        board.digital[p].mode = SERVO if p == pino else INPUT
    time.sleep(0.1)

def mover(a):
    global ang
    ang = clamp(a)
    board.digital[PINOS[idx]].write(ang)
    time.sleep(0.05)

def barra(a, larg=30):
    n = int((a / 180) * larg)
    return "[" + "#" * n + "-" * (larg - n) + f"] {a:3d}°"

def tela():
    os.system('cls')
    p = PINOS[idx]
    print("==================================================")
    print("   CALIBRACAO MANUAL  (1 servo energizado por vez)")
    print("==================================================")
    print(f"  Dedo selecionado : {NOMES[idx]}  (pino D{p})")
    print(f"  Posicao atual    : {barra(ang)}")
    print("--------------------------------------------------")
    print(f"  GRAVADO ->  ABERTO: {aberto[p]:>3}°    FECHADO: {fechado[p]:>3}°")
    print("==================================================")
    print("  1-5 = escolher dedo |  +/- = 1°  |  ]/[ = 10°")
    print("  A = gravar ABERTO   |  F = gravar FECHADO")
    print("  T = testar ciclo    |  S = SALVAR  |  ESC = sair")
    print("==================================================")

# inicia no primeiro dedo
energizar(PINOS[idx])
mover(aberto[PINOS[idx]])

while True:
    tela()
    k = msvcrt.getch()

    if k == b'\x1b':                       # ESC -> relaxa tudo e sai
        for p in PINOS:
            board.digital[p].mode = INPUT
        os.system('cls')
        print("\n  Todos os servos relaxados. Saindo com seguranca.\n")
        break
    elif k in (b'1', b'2', b'3', b'4', b'5'):
        idx = int(k) - 1
        energizar(PINOS[idx])
        mover(aberto[PINOS[idx]])
    elif k == b'\xe0':                      # setas
        k2 = msvcrt.getch()
        if k2 == b'M':   mover(ang + 1)
        elif k2 == b'K': mover(ang - 1)
        elif k2 == b'H': mover(ang + 10)
        elif k2 == b'P': mover(ang - 10)
    elif k == b'+':   mover(ang + 1)
    elif k == b'-':   mover(ang - 1)
    elif k == b']':   mover(ang + 10)
    elif k == b'[':   mover(ang - 10)
    elif k in (b'a', b'A'):
        aberto[PINOS[idx]] = ang
    elif k in (b'f', b'F'):
        fechado[PINOS[idx]] = ang
    elif k in (b't', b'T'):
        p = PINOS[idx]
        mover(aberto[p]);  time.sleep(0.8)
        mover(fechado[p]); time.sleep(0.8)
        mover(aberto[p]);  time.sleep(0.4)
    elif k in (b's', b'S'):
        with open("calibracao.txt", "w", encoding="utf-8") as f:
            f.write("pino,nome,aberto,fechado\n")
            for i, p in enumerate(PINOS):
                f.write(f"{p},{NOMES[i]},{aberto[p]},{fechado[p]}\n")
        tela()
        print("\n  >>> SALVO em calibracao.txt <<<")
        time.sleep(1.3)

board.exit()
