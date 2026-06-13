from pyfirmata import Arduino
b = Arduino('COM3')
print('OK:', b.get_firmata_version())
b.exit()
