from pyfirmata import Arduino, SERVO
import time
import msvcrt
import os

board = Arduino('COM3')
time.sleep(2)

pinos  = [6,         7,            8,       9,        10       ]
nomes  = ["Polegar", "Indicador",  "Medio", "Anelar", "Mindinho"]
fechado = [150,       140,          175,     140,       140     ]
aberto  = [0,         0,            0,       0,         0       ]

for p in pinos:
    board.digital[p].mode = SERVO

def barra(angulo, maximo=180, largura=40):
    preenchido = int((angulo / maximo) * largura)
    return "[" + "█" * preenchido + "░" * (largura - preenchido) + f"] {angulo:3d}°"

def tela(nome, pino, angulo, ang_fechado, modo):
    os.system('cls')
    print("╔══════════════════════════════════════════════╗")
    print("║       CALIBRAÇÃO — MÃO ROBÓTICA              ║")
    print("╠══════════════════════════════════════════════╣")
    print(f"║  Dedo  : {nome:<36}║")
    print(f"║  Pino  : {pino:<36}║")
    print("╠══════════════════════════════════════════════╣")
    print(f"║  POSIÇÃO ATUAL                               ║")
    print(f"║  {barra(angulo):<44}║")
    print("║                                              ║")
    print(f"║  0°{'':>10}90°{'':>10}180°             ║")
    print("╠══════════════════════════════════════════════╣")

    if modo == "aberto":
        print(f"║  🎯 Calibrando: ABERTO (posição estendida)  ║")
        print(f"║  ✅ Fechado já salvo: {ang_fechado}°{'':<24}║")
    else:
        print(f"║  🎯 Calibrando: FECHADO (posição curvada)   ║")
        print(f"║  ✅ Aberto já salvo : {aberto[pinos.index(pino)]}°{'':<24}║")

    print("╠══════════════════════════════════════════════╣")
    print("║  ◄ ◄  tecla A ou ←  : -10°                  ║")
    print("║  ◄    tecla Z ou ,  : -1°                    ║")
    print("║  ►    tecla X ou .  : +1°                    ║")
    print("║  ► ►  tecla D ou →  : +10°                   ║")
    print("║  F    : testar ciclo abrir/fechar            ║")
    print("║  ENTER: confirmar e ir pro próximo           ║")
    print("╚══════════════════════════════════════════════╝")

def mover(pino, angulo):
    angulo = max(0, min(180, angulo))
    board.digital[pino].write(angulo)
    time.sleep(0.05)
    return angulo

def calibrar_dedo(i, pino, nome, modo="aberto"):
    angulo = aberto[i] if modo == "aberto" else fechado[i]
    mover(pino, angulo)

    while True:
        tela(nome, pino, angulo, fechado[i], modo)

        tecla = msvcrt.getch()

        # Setas (retornam 2 bytes: b'\xe0' + código)
        if tecla == b'\xe0':
            tecla2 = msvcrt.getch()
            if tecla2 == b'K':   # ← seta esquerda
                angulo = mover(pino, angulo - 10)
            elif tecla2 == b'M': # → seta direita
                angulo = mover(pino, angulo + 10)
        elif tecla in (b'a', b'A'):
            angulo = mover(pino, angulo - 10)
        elif tecla in (b'd', b'D'):
            angulo = mover(pino, angulo + 10)
        elif tecla in (b'z', b'Z', b','):
            angulo = mover(pino, angulo - 1)
        elif tecla in (b'x', b'X', b'.'):
            angulo = mover(pino, angulo + 1)
        elif tecla in (b'f', b'F'):
            # Testa ciclo completo
            os.system('cls')
            print(f"\n  Testando ciclo do {nome}...")
            print(f"  Fechando ({fechado[i]}°)...")
            mover(pino, fechado[i])
            time.sleep(1.5)
            print(f"  Abrindo ({angulo}°)...")
            mover(pino, angulo)
            time.sleep(1.5)
            print("  Pronto! Pressione qualquer tecla para continuar...")
            msvcrt.getch()
        elif tecla in (b'\r', b'\n'):  # Enter
            return angulo

# ── CALIBRAÇÃO ABERTO ──────────────────────────────────────
os.system('cls')
print("\n  Conectado! Iniciando calibração...\n")
print("  Vamos calibrar a posição ABERTA de cada dedo.")
print("  Use as teclas para mover o servo até o dedo ficar")
print("  completamente ESTENDIDO (aberto).")
print("\n  Pressione qualquer tecla para começar...")
msvcrt.getch()

for i, (pino, nome) in enumerate(zip(pinos, nomes)):
    aberto[i] = calibrar_dedo(i, pino, nome, modo="aberto")

# ── CALIBRAÇÃO FECHADO ─────────────────────────────────────
os.system('cls')
print("\n  Agora vamos calibrar a posição FECHADA de cada dedo.")
print("  Use as teclas para mover o servo até o dedo ficar")
print("  completamente CURVADO (fechado).")
print("\n  Pressione qualquer tecla para começar...")
msvcrt.getch()

for i, (pino, nome) in enumerate(zip(pinos, nomes)):
    fechado[i] = calibrar_dedo(i, pino, nome, modo="fechado")

# ── RESULTADO ─────────────────────────────────────────────
os.system('cls')
print("╔══════════════════════════════════════════════╗")
print("║         CALIBRAÇÃO CONCLUÍDA! ✅              ║")
print("╠══════════════════════════════════════════════╣")
print(f"║  {'Dedo':<12} {'Pino':<6} {'Aberto':>8} {'Fechado':>8}   ║")
print("╠══════════════════════════════════════════════╣")
for i, (pino, nome) in enumerate(zip(pinos, nomes)):
    print(f"║  {nome:<12} {pino:<6} {aberto[i]:>6}°  {fechado[i]:>6}°      ║")
print("╚══════════════════════════════════════════════╝")

# Salva calibração
with open("calibracao.txt", "w") as f:
    f.write("pino,nome,aberto,fechado\n")
    for i, (pino, nome) in enumerate(zip(pinos, nomes)):
        f.write(f"{pino},{nome},{aberto[i]},{fechado[i]}\n")

print("\n  Salvo em calibracao.txt")
print("  Atualizando servo_braco3d.py automaticamente...")

# Atualiza servo_braco3d.py com os ângulos calibrados
novo_abrir_fechar = f"""def abrir_fechar(pin, on_off):
    angulos_aberto  = {{{', '.join(f'{p}: {a}' for p, a in zip(pinos, aberto))}}}
    angulos_fechado = {{{', '.join(f'{p}: {f}' for p, f in zip(pinos, fechado))}}}
    if on_off == 1:
        rotateServo(pin, angulos_aberto[pin])
    elif on_off == 0:
        rotateServo(pin, angulos_fechado[pin])
"""

with open("servo_braco3d.py", "r") as f:
    conteudo = f.read()

inicio = conteudo.find("def abrir_fechar")
fim    = conteudo.find("\ndef ", inicio + 1)
if fim == -1:
    fim = len(conteudo)

novo_conteudo = conteudo[:inicio] + novo_abrir_fechar + conteudo[fim:]
with open("servo_braco3d.py", "w") as f:
    f.write(novo_conteudo)

print("  servo_braco3d.py atualizado com sucesso!")
print("\n  Pressione qualquer tecla para sair...")
msvcrt.getch()
board.exit()
