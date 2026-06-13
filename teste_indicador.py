"""
Teste isolado do servo do INDICADOR (pino D7).

Move o servo dentro da faixa SEGURA (10-170) e pausa em cada posicao.
- Se ele for ate cada angulo e PARAR  -> servo BOM.
- Se ele GIRAR sem parar               -> servo espanado (morto).

DICA: teste com o nylon SOLTO (sem carga) pra nao forcar nada.
Para abortar a qualquer momento: Ctrl + C.
"""
from pyfirmata import Arduino, SERVO
import time

PINO = 7   # Indicador

# Descobre a porta (tenta COM3, senao a primeira disponivel)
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

print(f"\nTestando o servo do INDICADOR (pino D{PINO}).")
print("Observe: ele deve ir ate cada angulo e PARAR (nao girar sem parar).\n")

def vai(ang):
    print(f"  -> {ang} graus")
    board.digital[PINO].write(ang)
    time.sleep(1.2)

try:
    vai(90)    # meio
    vai(10)    # limite aberto (seguro)
    vai(90)
    vai(170)   # limite fechado (seguro)
    vai(90)
    print("\nTeste concluido.")
    print("Parou em cada posicao? -> servo BOM.")
    print("Girou sem parar?        -> servo espanado (troque).")
finally:
    board.exit()
    print("Conexao encerrada.")
