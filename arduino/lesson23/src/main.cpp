#include <Arduino.h>

const uint8_t pwmPin = 9;
const uint8_t dutyValues[] = {0, 64, 128, 192, 255};
const uint8_t dutyCount = sizeof(dutyValues) / sizeof(dutyValues[0]);

void setup() {
    pinMode(pwmPin, OUTPUT);
    Serial.begin(9600);
}

void loop() {
    for (uint8_t i = 0; i < dutyCount; ++i) {
        analogWrite(pwmPin, dutyValues[i]);
        Serial.print("PWM duty value on pin 9: ");
        Serial.println(dutyValues[i]);
        delay(1000);
    }
}
