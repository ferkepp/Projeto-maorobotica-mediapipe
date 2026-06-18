from pyfirmata import Arduino, SERVO, INPUT, util
import time
import os
import csv

# ── Porta serial: tenta a COM padrao, senao detecta automaticamente ──────────
PORTA_PADRAO = "COM3"

def _detecta_porta():
    """Retorna a porta do Arduino. Tenta a padrao; se nao existir, procura
    qualquer porta serial disponivel e usa a primeira."""
    try:
        from serial.tools import list_ports
        portas = list(list_ports.comports())
    except Exception:
        return PORTA_PADRAO
    nomes = [p.device for p in portas]
    if PORTA_PADRAO in nomes:
        return PORTA_PADRAO
    if portas:
        print(f"servo_braco3d: COM3 nao encontrada. Usando {portas[0].device} "
              f"({portas[0].description})")
        return portas[0].device
    raise RuntimeError(
        "Nenhuma porta serial encontrada. Verifique se o Arduino esta "
        "conectado (cabo USB) e se o Serial Monitor esta fechado.")

# ============================================================================
#  CONTROLE DOS SERVOS — com protecoes contra travamento/giro descontrolado
# ============================================================================

# ── Limites de SEGURANCA (guard-rails) ───────────────────────────────────────
# Nunca comanda o servo para os extremos absolutos (0/180): isso joga o dedo
# contra o batente mecanico, gera "stall" (servo travado empurrando) e espana
# a engrenagem — o que faz o SG90 girar 360 graus sem parar. Margem de folga:
SERVO_MIN = 10     # nunca abaixo disso
SERVO_MAX = 170    # nunca acima disso

# ── Servos DANIFICADOS (espanados) ───────────────────────────────────────────
# Pinos listados aqui NAO recebem sinal: o servo fica relaxado (nao gira, nao
# trava). Assim a mao funciona com os demais dedos enquanto o servo nao chega.
# >>> Quando trocar o servo por um novo, REMOVA o pino daqui. <<<
DESABILITADOS = set()  # nenhum servo desabilitado (indicador trocado por um novo)

# ── Conexao ──────────────────────────────────────────────────────────────────
_porta = _detecta_porta()
print(f"servo_braco3d: conectando em {_porta}...")
board = Arduino(_porta)
time.sleep(2)      # aguarda o Arduino inicializar antes de configurar pinos

# Thread que DRENA o buffer serial de entrada. Sem isto, os dados que o Firmata
# envia de volta se acumulam e, com o tempo, travam/atrasam a comunicacao — o
# que faz servos nao responderem ou se comportarem de forma erratica.
_iter = util.Iterator(board)
_iter.start()
time.sleep(0.2)

pin1 = 6   # Polegar
pin2 = 7   # Indicador
pin3 = 8   # Médio
pin4 = 9   # Anelar
pin5 = 10  # Mindinho
PINOS = [pin1, pin2, pin3, pin4, pin5]

for p in PINOS:
    # Servo danificado fica como INPUT (sem sinal/relaxado); os demais em SERVO
    board.digital[p].mode = INPUT if p in DESABILITADOS else SERVO

# ── Carrega angulos calibrados do calibracao.txt (com clamp de seguranca) ────
def _clamp(a):
    return int(max(SERVO_MIN, min(SERVO_MAX, a)))

# Valores padrao (caso o arquivo nao exista) — ja dentro da faixa segura
angulos_aberto  = {6: 70, 7: 10, 8: 10, 9: 10, 10: 10}
angulos_fechado = {6: 170, 7: 170, 8: 170, 9: 170, 10: 170}

_cal = os.path.join(os.path.dirname(os.path.abspath(__file__)), "calibracao.txt")
if os.path.exists(_cal):
    try:
        with open(_cal, "r", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                p = int(row["pino"])
                angulos_aberto[p]  = _clamp(int(row["aberto"]))
                angulos_fechado[p] = _clamp(int(row["fechado"]))
        print("servo_braco3d: calibracao carregada de calibracao.txt (clamp",
              f"{SERVO_MIN}-{SERVO_MAX})")
    except Exception as e:
        print("servo_braco3d: erro ao ler calibracao.txt, usando padrao:", e)

# ── Estado do ultimo angulo escrito por pino (evita reescrever igual) ────────
_ultimo_angulo = {}

def rotateServo(pino, angle):
    """Escreve um angulo no servo com clamp de seguranca e SEM reescrever o
    mesmo valor (evita flood serial e stall continuo)."""
    if pino in DESABILITADOS:
        return                       # servo desabilitado: nao envia sinal nenhum
    angle = _clamp(angle)
    if _ultimo_angulo.get(pino) == angle:
        return                       # ja esta nesse angulo: nao reescreve
    board.digital[pino].write(angle)
    _ultimo_angulo[pino] = angle
    time.sleep(0.015)

def abrir_fechar(pin, on_off):
    # Usa os angulos carregados do calibracao.txt (fonte UNICA de verdade).
    # Editar o calibracao.txt agora afeta o sistema de verdade.
    if on_off == 1:
        rotateServo(pin, angulos_aberto.get(pin, SERVO_MIN))
    elif on_off == 0:
        rotateServo(pin, angulos_fechado.get(pin, SERVO_MAX))

def abrir_todos():
    """Abre todos os dedos — usado na inicializacao e no encerramento."""
    for pin in PINOS:
        abrir_fechar(pin, 1)

def arranque_suave(passo=5, intervalo=0.015, pausa_dedo=0.12):
    """Abre os dedos SUAVEMENTE, um por um, partindo da posicao baixa (~SERVO_MIN)
    onde eles ficam apos o reset automatico do Arduino ao abrir a porta serial.
    Evita o movimento brusco de 'fecha-abre' e reduz o pico de corrente."""
    for pin in PINOS:
        if pin in DESABILITADOS:
            continue
        destino = _clamp(angulos_aberto.get(pin, SERVO_MIN))
        if destino >= SERVO_MIN:
            seq = list(range(SERVO_MIN, destino, passo)) + [destino]
        else:
            seq = list(range(SERVO_MIN, destino, -passo)) + [destino]
        for a in seq:
            board.digital[pin].write(a)
            time.sleep(intervalo)
        _ultimo_angulo[pin] = destino
        time.sleep(pausa_dedo)   # pausa entre dedos: escalona a corrente

def encerrar():
    """Abre todos os dedos (posicao relaxada) e fecha a conexao."""
    abrir_todos()
    time.sleep(0.3)
    board.exit()

def testeTodos():
    for p in PINOS:
        rotateServo(p, SERVO_MIN)
    time.sleep(1)
    for p in PINOS:
        rotateServo(p, 150)
        time.sleep(1)
        rotateServo(p, SERVO_MIN)
        time.sleep(1)
