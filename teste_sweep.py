from pyfirmata import Arduino, SERVO
import msvcrt
import time
import os

board = Arduino('COM3')
time.sleep(2)

pinos = [6,         7,            8,       9,        10       ]
nomes = ["Polegar", "Indicador",  "Medio", "Anelar", "Mindinho"]

for p in pinos:
    board.digital[p].mode = SERVO

def barra(angulo, largura=36):
    pos = int((angulo / 180) * largura)
    bar = "░" * pos + "▓" + "░" * (largura - pos)
    return f"[{bar}] {angulo:3d}°"

fechados = {}
abertos  = {}

for i, (pino, nome) in enumerate(zip(pinos, nomes)):

    # ── FASE 1: achar FECHADO ─────────────────────────────
    angulo = 0
    board.digital[pino].write(angulo)
    time.sleep(0.5)

    while True:
        os.system('cls')
        print("╔══════════════════════════════════════════╗")
        print(f"║  {nome.upper()} (pino {pino}) — FASE 1/2: FECHADO  ║")
        print("╠══════════════════════════════════════════╣")
        print(f"║  {barra(angulo):<42}║")
        print("║                                          ║")
        print("║  ← A : -10°     Z : -1°                 ║")
        print("║  → D : +10°     X : +1°                 ║")
        print("║                                          ║")
        print("║  Mova até o dedo fechar COMPLETAMENTE    ║")
        print("║  Depois pressione ENTER para confirmar   ║")
        print("╚══════════════════════════════════════════╝")

        t = msvcrt.getch()
        if t == b'\xe0':
            t2 = msvcrt.getch()
            if t2 == b'K': angulo = max(0,   angulo - 10)
            if t2 == b'M': angulo = min(180, angulo + 10)
        elif t in (b'a', b'A'): angulo = max(0,   angulo - 10)
        elif t in (b'd', b'D'): angulo = min(180, angulo + 10)
        elif t in (b'z', b'Z'): angulo = max(0,   angulo - 1)
        elif t in (b'x', b'X'): angulo = min(180, angulo + 1)
        elif t in (b'\r', b'\n'):
            fechados[pino] = angulo
            break

        board.digital[pino].write(angulo)
        time.sleep(0.03)

    # ── FASE 2: achar ABERTO ──────────────────────────────
    while True:
        os.system('cls')
        print("╔══════════════════════════════════════════╗")
        print(f"║  {nome.upper()} (pino {pino}) — FASE 2/2: ABERTO   ║")
        print("╠══════════════════════════════════════════╣")
        print(f"║  {barra(angulo):<42}║")
        print("║                                          ║")
        print(f"║  ✅ Fechado salvo: {fechados[pino]}°{'':<22}║")
        print("║                                          ║")
        print("║  ← A : -10°     Z : -1°                 ║")
        print("║  → D : +10°     X : +1°                 ║")
        print("║                                          ║")
        print("║  Mova até o dedo abrir COMPLETAMENTE     ║")
        print("║  Depois pressione ENTER para confirmar   ║")
        print("╚══════════════════════════════════════════╝")

        t = msvcrt.getch()
        if t == b'\xe0':
            t2 = msvcrt.getch()
            if t2 == b'K': angulo = max(0,   angulo - 10)
            if t2 == b'M': angulo = min(180, angulo + 10)
        elif t in (b'a', b'A'): angulo = max(0,   angulo - 10)
        elif t in (b'd', b'D'): angulo = min(180, angulo + 10)
        elif t in (b'z', b'Z'): angulo = max(0,   angulo - 1)
        elif t in (b'x', b'X'): angulo = min(180, angulo + 1)
        elif t in (b'\r', b'\n'):
            abertos[pino] = angulo
            break

        board.digital[pino].write(angulo)
        time.sleep(0.03)

# ── RESULTADO ─────────────────────────────────────────────
os.system('cls')
print("╔══════════════════════════════════════════╗")
print("║        CALIBRAÇÃO CONCLUÍDA ✅            ║")
print("╠══════════════════════════════════════════╣")
print(f"║  {'Dedo':<12}{'Pino':>5}{'Fechado':>9}{'Aberto':>9}   ║")
print("╠══════════════════════════════════════════╣")
for pino, nome in zip(pinos, nomes):
    print(f"║  {nome:<12}{pino:>5}{fechados[pino]:>8}° {abertos[pino]:>8}°   ║")
print("╚══════════════════════════════════════════╝")

# ── SALVA calibracao.txt ──────────────────────────────────
with open("calibracao.txt", "w") as f:
    f.write("pino,nome,aberto,fechado\n")
    for pino, nome in zip(pinos, nomes):
        f.write(f"{pino},{nome},{abertos[pino]},{fechados[pino]}\n")

# ── ATUALIZA servo_braco3d.py ─────────────────────────────
with open("servo_braco3d.py", "r", encoding="utf-8") as f:
    cod = f.read()

nova_fn = f"""def abrir_fechar(pin, on_off):
    # Ângulos calibrados fisicamente
    angulos_aberto  = {{{', '.join(f'{p}: {abertos[p]}' for p in pinos)}}}
    angulos_fechado = {{{', '.join(f'{p}: {fechados[p]}' for p in pinos)}}}
    if on_off == 1:
        rotateServo(pin, angulos_aberto[pin])
    elif on_off == 0:
        rotateServo(pin, angulos_fechado[pin])
"""

ini = cod.find("def abrir_fechar")
fim = cod.find("\ndef ", ini + 1)
fim = fim if fim != -1 else len(cod)

with open("servo_braco3d.py", "w", encoding="utf-8") as f:
    f.write(cod[:ini] + nova_fn + cod[fim:])

print("\n  servo_braco3d.py atualizado!")
print("\n  Testando ciclo completo de todos os dedos...")
time.sleep(1)

# ── TESTE FINAL ───────────────────────────────────────────
for pino, nome in zip(pinos, nomes):
    print(f"  Fechando {nome}...")
    board.digital[pino].write(fechados[pino])
time.sleep(2)

for pino, nome in zip(pinos, nomes):
    print(f"  Abrindo {nome}...")
    board.digital[pino].write(abertos[pino])
time.sleep(2)

print("\n  Todos os dedos devem estar abertos agora.")
print("  Pressione qualquer tecla para sair.")
msvcrt.getch()
board.exit()
