/*
  Teste de Servo — Pinos 6 ao 10
  Testa cada pino do projeto (D6 a D10) um por vez.
  Observe qual servo se mexe e anote o pino correspondente.
*/

#include <Servo.h>

Servo servo;
int pinos[] = {6, 7, 8, 9, 10};
int numPinos = 5;

void setup() {
  Serial.begin(9600);
  Serial.println("=== TESTE DE SERVO ===");
  Serial.println("Testando pinos 6, 7, 8, 9, 10 em sequencia...");
  Serial.println("Observe qual servo se mexe em cada pino.");
}

void loop() {
  for (int i = 0; i < numPinos; i++) {
    int pino = pinos[i];

    Serial.print(">> Testando PINO ");
    Serial.println(pino);

    servo.attach(pino);

    // Vai para 0 graus
    servo.write(0);
    delay(1000);

    // Vai para 90 graus
    servo.write(90);
    delay(1000);

    // Vai para 180 graus
    servo.write(180);
    delay(1000);

    // Volta ao centro
    servo.write(90);
    delay(500);

    servo.detach();
    delay(500);
  }

  Serial.println("--- Ciclo completo. Repetindo em 3 segundos... ---");
  delay(3000);
}
