#include <Arduino.h>


void setup() {
    Serial.begin(9600);

    const int temperatureC = 32;
    const int warningLimitC = 30;
    const bool systemEnabled = true;

    if (!systemEnabled || temperatureC < 0) {
        Serial.println("System is disabled or temperature is below zero");
    } else if (systemEnabled && temperatureC >= warningLimitC) {
        Serial.println("Warning: temperature is high");
    } else if (temperatureC >= 20 && temperatureC < warningLimitC) {
        Serial.println("Temperature is in the normal range");
    } else {
        Serial.println("Temperature is below the normal range");
    }
}

void loop() {
}
