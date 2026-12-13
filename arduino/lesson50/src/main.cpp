#include <Arduino.h>

void setup() {
    Serial.begin(9600);
    int value = -17;
    int bounded = constrain(1200, 0, 1023);
    long converted = map(bounded, 0, 1023, 0, 5000);
    Serial.print("abs: "); Serial.println(abs(value));
    Serial.print("min: "); Serial.println(min(12, 8));
    Serial.print("max: "); Serial.println(max(12, 8));
    Serial.print("constrained: "); Serial.println(bounded);
    Serial.print("mapped: "); Serial.println(converted);
}

void loop() {}
