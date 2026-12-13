#include <Arduino.h>

const uint8_t pwmPin = 9;
const uint8_t levels[] = {0, 64, 128, 192, 255};

void setup() {
    pinMode(pwmPin, OUTPUT);
    Serial.begin(9600);
}

void loop() {
    for (uint8_t i = 0; i < sizeof(levels) / sizeof(levels[0]); ++i) {
        analogWrite(pwmPin, levels[i]);
        Serial.print("analogWrite value: "); Serial.println(levels[i]);
        delay(1000);
    }
}
