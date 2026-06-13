import servo_braco3d as mao
import time

pinos = [6,          7,            8,       9,        10       ]
nomes = ["Polegar",  "Indicador",  "Medio", "Anelar", "Mindinho"]

print("[1] Conectado. Firmware:", mao.board.get_firmata_version())
print("[2] Iniciando teste com ângulos calibrados...\n")
time.sleep(2)

for pino, nome in zip(pinos, nomes):
    print(f"  Abrindo  {nome} (pino {pino})...")
    mao.abrir_fechar(pino, 1)
    time.sleep(2)

    print(f"  Fechando {nome} (pino {pino})...")
    mao.abrir_fechar(pino, 0)
    time.sleep(2)

    print(f"  Abrindo  {nome} novamente...")
    mao.abrir_fechar(pino, 1)
    time.sleep(2)
    print()

print("[3] Teste concluido!")
mao.board.exit()
