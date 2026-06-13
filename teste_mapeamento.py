from pyfirmata import Arduino, SERVO
import time

b = Arduino('COM3')
print('Conectado!')
time.sleep(2)

pinos = [6, 7, 8, 9, 10]

for pino in pinos:
    b.digital[pino].mode = SERVO
    input(f'\n>>> Pressione ENTER para testar o PINO {pino}...')
    print(f'    Movendo pino {pino} para 150 graus...')
    b.digital[pino].write(150)
    time.sleep(2)
    print(f'    Voltando pino {pino} para 0...')
    b.digital[pino].write(0)
    time.sleep(2)
    dedo = input(f'    Qual dedo mexeu no pino {pino}? (polegar/indicador/medio/anelar/mindinho/nenhum): ')
    print(f'    >> Pino {pino} = {dedo}')

b.exit()
print('\nMapeamento concluido!')
