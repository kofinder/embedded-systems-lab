#include <Arduino.h>

const uint8_t analogPin = A0;

void setup() {
    Serial.begin(9600);
}

void loop() {
    int rawValue = analogRead(analogPin);
    float estimatedVoltage = rawValue * (5.0f / 1023.0f);

    Serial.print("ADC raw (0..1023): ");
    Serial.print(rawValue);
    Serial.print("  estimated volts: ");
    Serial.println(estimatedVoltage, 2);

    delay(1000);
}
