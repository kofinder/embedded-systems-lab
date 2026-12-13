#include <Arduino.h>

void setup() {
    Serial.begin(9600);
    randomSeed(1);  // Fixed seed makes the run repeatable on the same core.
}

void loop() {
    long value = random(10, 100);  // 10 inclusive, 100 exclusive.
    Serial.print("pseudo-random value [10, 100): ");
    Serial.println(value);
    delay(1000);
}
