#include <Arduino.h>

void setup() {
    Serial.begin(9600);
    analogReference(DEFAULT);
    Serial.println("Reading A0; an unconnected pin is not a stable signal.");
}

void loop() {
    int raw = analogRead(A0);
    Serial.print("raw ADC count: "); Serial.println(raw);
    delay(500);
}
