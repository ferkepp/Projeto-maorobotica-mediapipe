from pyfirmata import Arduino, SERVO
import time

print("Conectando ao Arduino...")
board = Arduino('COM3')
time.sleep(2)

pinos = [6, 7, 8, 9, 10]
nomes = ["Polegar", "Indicador", "Medio", "Anelar", "Mindinho"]

for p in pinos:
    board.digital[p].mode = SERVO

# Angulos atuais de aberto
angulos_aberto = {6: 70, 7: 90, 8: 100, 9: 70, 10: 60}

print("\nMovendo todos os dedos para ABERTO...")
for pino, nome in zip(pinos, nomes):
    board.digital[pino].write(angulos_aberto[pino])
    print(f"  {nome} (D{pino}) -> {angulos_aberto[pino]} graus")
    time.sleep(0.3)

print("\n✅ Mao na posicao ABERTO. Tire a foto agora.")
print("Pressione ENTER para sair...")
input()
board.exit()
