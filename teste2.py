from pyfirmata import Arduino, SERVO
import time

b = Arduino('COM3')
print('[1] Conectado:', b.get_firmata_version())

b.digital[10].mode = SERVO
print('[2] Indo para 0 graus...')
b.digital[10].write(0)
time.sleep(2)

print('[3] Indo para 150 graus...')
b.digital[10].write(150)
time.sleep(3)

print('[4] Voltando para 0...')
b.digital[10].write(0)
time.sleep(2)

b.exit()
print('[5] Fim.')
