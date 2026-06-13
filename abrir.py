"""Abre todos os dedos (posicao segura de descanso) e mantem ate ENTER.
Util para o teste isolado dos servos e para deixar a mao em posicao aberta.
"""
import servo_braco3d as mao
import time

print("\nAbrindo todos os dedos...")
mao.abrir_todos()
time.sleep(1)
print("Todos os dedos ABERTOS.")
print("Observe os servos: nenhum deve girar/tremer sozinho.")
print("Pressione ENTER para encerrar...")
input()
mao.encerrar()
print("Encerrado.")
