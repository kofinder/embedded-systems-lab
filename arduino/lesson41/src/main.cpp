#include <Arduino.h>

void setup() {
    Serial.begin(9600);
    int value = 10;
    Serial.print("start: "); Serial.println(value);
    value += 5;
    Serial.print("after += 5: "); Serial.println(value);
    value -= 2;
    Serial.print("after -= 2: "); Serial.println(value);
    value *= 3;
    Serial.print("after *= 3: "); Serial.println(value);
    value /= 2;
    Serial.print("after /= 2 (integer division): "); Serial.println(value);
    value %= 4;
    Serial.print("after %= 4: "); Serial.println(value);
}

void loop() {}
