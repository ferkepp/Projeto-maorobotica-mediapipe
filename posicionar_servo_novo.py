"""
Posicionar e conhecer um servo NOVO antes de colar na mao.

Use ANTES de colar o servo e ANTES de prender o nylon.
Conecte o servo (sinal/5V/GND), escolha o pino e veja para onde o braco gira.

Teclas:
  0      -> vai para SERVO_MIN (limite "0", posicao aberta segura)
  9      -> vai para SERVO_MAX (limite "fechado")
  5      -> vai para o meio (90)
  + / -  -> ajusta 1 grau
  ] / [  -> ajusta 10 graus
  ESC    -> parada de emergencia (relaxa o servo) e sai
"""
from pyfirmata import Arduino, SERVO, INPUT
import time
import msvcrt
import os
import sys

SERVO_MIN = 10
SERVO_MAX = 170

# Pino vem por argumento: ex.  python posicionar_servo_novo.py 10
# (6=Polegar 7=Indicador 8=Medio 9=Anelar 10=Mindinho). Padrao: 7.
PINO = int(sys.argv[1]) if len(sys.argv) > 1 else 7

# Porta (tenta COM3, senao a primeira disponivel)
porta = "COM3"
try:
    from serial.tools import list_ports
    nomes = [p.device for p in list_ports.comports()]
    if "COM3" not in nomes and nomes:
        porta = nomes[0]
except Exception:
    pass

print(f"Conectando em {porta}...")
board = Arduino(porta)
time.sleep(2)
board.digital[PINO].mode = SERVO

def mover(ang):
    ang = max(SERVO_MIN, min(SERVO_MAX, ang))
    board.digital[PINO].write(ang)
    time.sleep(0.05)
    return ang

def tela(ang):
    os.system('cls')
    print("╔════════════════════════════════════════════════╗")
    print("║   POSICIONAR SERVO NOVO (antes de colar)       ║")
    print("╠════════════════════════════════════════════════╣")
    print(f"║   Pino testado : D{PINO:<28}║")
    print(f"║   Angulo atual : {ang:>3}°{'':<26}║")
    print("╠════════════════════════════════════════════════╣")
    print("║   0  -> 10°  (posicao ABERTA / 'zero' seguro)  ║")
    print("║   9  -> 170° (posicao FECHADA)                 ║")
    print("║   5  -> 90°  (meio)                            ║")
    print("║   +/-  ajuste 1°    ]/[  ajuste 10°            ║")
    print("║   ESC  -> parar (relaxa o servo) e sair        ║")
    print("╚════════════════════════════════════════════════╝")
    print("\n  Observe para que lado o braco gira ao mudar o angulo.")

ang = mover(SERVO_MIN)   # comeca no 'zero' seguro
while True:
    tela(ang)
    k = msvcrt.getch()
    if k == b'\x1b':                      # ESC
        board.digital[PINO].mode = INPUT  # relaxa
        print("\n  Servo relaxado. Encerrando...")
        break
    elif k == b'\xe0':
        k2 = msvcrt.getch()
        if k2 == b'M':   ang = mover(ang + 1)
        elif k2 == b'K': ang = mover(ang - 1)
        elif k2 == b'H': ang = mover(ang + 10)
        elif k2 == b'P': ang = mover(ang - 10)
    elif k == b'0': ang = mover(SERVO_MIN)
    elif k == b'9': ang = mover(SERVO_MAX)
    elif k == b'5': ang = mover(90)
    elif k in (b'+', b'd', b'D'): ang = mover(ang + 1)
    elif k in (b'-', b'a', b'A'): ang = mover(ang - 1)
    elif k == b']': ang = mover(ang + 10)
    elif k == b'[': ang = mover(ang - 10)

board.exit()
