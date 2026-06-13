"""
PARADA DE EMERGENCIA dos servos.

Corta o sinal PWM de todos os servos (eles relaxam e param de ser acionados)
e fecha a conexao. Rode isto se algum servo enlouquecer:

    python parar.py

OBS: para um servo com a engrenagem ESPANADA, cortar o sinal ajuda, mas a
garantia total e DESLIGAR A FONTE (tirar da tomada/USB).
"""
from pyfirmata import Arduino, INPUT
import time

PINOS = [6, 7, 8, 9, 10]

# Descobre a porta (tenta COM3, senao a primeira disponivel)
porta = "COM3"
try:
    from serial.tools import list_ports
    nomes = [p.device for p in list_ports.comports()]
    if "COM3" not in nomes and nomes:
        porta = nomes[0]
except Exception:
    pass

print(f"Conectando em {porta} para PARAR os servos...")
board = Arduino(porta)
time.sleep(1)

for p in PINOS:
    board.digital[p].mode = INPUT      # detach do servo -> corta o acionamento

print(">>> Sinal cortado: todos os servos relaxados. <<<")
print("Agora pode desligar a fonte com seguranca.")
board.exit()
