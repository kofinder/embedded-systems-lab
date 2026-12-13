#include <Arduino.h>

unsigned long lastFast = 0;
unsigned long lastSlow = 0;
const unsigned long fastInterval = 500UL;
const unsigned long slowInterval = 2000UL;

void setup() {
    Serial.begin(9600);
}

void loop() {
    unsigned long now = millis();
    if (now - lastFast >= fastInterval) {
        lastFast = now;
        Serial.println("fast event");
    }
    if (now - lastSlow >= slowInterval) {
        lastSlow = now;
        Serial.println("slow event");
    }
}
