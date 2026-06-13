"""
Testa os angulos calibrados lendo diretamente do calibracao.txt
Cicla: ABERTO -> FECHADO -> ABERTO -> FECHADO
"""
from pyfirmata import Arduino, SERVO
import time
import csv

print("Conectando ao Arduino...")
board = Arduino('COM3')
time.sleep(2)
print("Conectado!\n")

# Le os angulos do arquivo de calibracao
pinos   = []
nomes   = []
abertos  = {}
fechados = {}

with open("calibracao.txt", "r") as f:
    reader = csv.DictReader(f)
    for row in reader:
        p = int(row["pino"])
        pinos.append(p)
        nomes.append(row["nome"])
        abertos[p]  = int(row["aberto"])
        fechados[p] = int(row["fechado"])
        board.digital[p].mode = SERVO

print("Angulos calibrados carregados:")
for p, n in zip(pinos, nomes):
    print(f"  {n:<12} (D{p}) — aberto: {abertos[p]}°  fechado: {fechados[p]}°")

def mover_todos(angulos, label):
    print(f"\n>>> {label}")
    for p, n in zip(pinos, nomes):
        board.digital[p].write(angulos[p])
        print(f"    {n} -> {angulos[p]}°")
        time.sleep(0.1)

print("\nIniciando teste em 2 segundos...")
time.sleep(2)

for ciclo in range(2):
    print(f"\n{'='*30}  CICLO {ciclo+1}  {'='*30}")
    mover_todos(abertos,  "MAO ABERTA")
    time.sleep(2)
    mover_todos(fechados, "MAO FECHADA")
    time.sleep(2)

mover_todos(abertos, "Voltando para ABERTO (posicao final)")
print("\n✅ Teste concluido!")
board.exit()
