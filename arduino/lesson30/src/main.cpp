#include <Arduino.h>

void setup() {
    Serial.begin(9600);
}

void loop() {
    unsigned long startMillis = millis();
    unsigned long startMicros = micros();

    delayMicroseconds(100);

    unsigned long elapsedMicros = micros() - startMicros;
    unsigned long elapsedMillis = millis() - startMillis;

    Serial.print("millis since start: "); Serial.println(millis());
    Serial.print("elapsed micros (includes code): "); Serial.println(elapsedMicros);
    Serial.print("elapsed millis: "); Serial.println(elapsedMillis);
    delay(1000);
}
