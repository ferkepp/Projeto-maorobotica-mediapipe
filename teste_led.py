from pyfirmata import Arduino
import time

print("Conectando...")
board = Arduino('COM3')
print("Conectado. O LED 'L' (pino 13) deve piscar 5 vezes.")
print("Se piscar, comunicacao Arduino<->Python esta 100% OK.")

for i in range(5):
    board.digital[13].write(1)
    print(f"  LED ON  ({i+1}/5)")
    time.sleep(0.5)
    board.digital[13].write(0)
    print(f"  LED OFF ({i+1}/5)")
    time.sleep(0.5)

board.exit()
print("Pronto.")
