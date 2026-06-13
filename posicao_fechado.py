from pyfirmata import Arduino, SERVO
import time

print("Conectando ao Arduino...")
board = Arduino('COM3')
time.sleep(2)

pinos = [6, 7, 8, 9, 10]
nomes = ["Polegar", "Indicador", "Medio", "Anelar", "Mindinho"]

for p in pinos:
    board.digital[p].mode = SERVO

# Angulos atuais de fechado
angulos_fechado = {6: 0, 7: 180, 8: 180, 9: 180, 10: 180}

print("\nMovendo todos os dedos para FECHADO...")
for pino, nome in zip(pinos, nomes):
    board.digital[pino].write(angulos_fechado[pino])
    print(f"  {nome} (D{pino}) -> {angulos_fechado[pino]} graus")
    time.sleep(0.3)

print("\n✅ Mao na posicao FECHADO. Tire a foto agora.")
print("Pressione ENTER para sair...")
input()
board.exit()
