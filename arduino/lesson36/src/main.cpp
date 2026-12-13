#include <Arduino.h>

const uint8_t interruptPin = 2;
volatile uint16_t interruptCount = 0;
uint16_t lastReportedCount = 0;

void onFallingEdge() {
    ++interruptCount;
}

void setup() {
    Serial.begin(9600);
    pinMode(interruptPin, INPUT_PULLUP);
    attachInterrupt(digitalPinToInterrupt(interruptPin), onFallingEdge, FALLING);
    Serial.println("D2-to-GND pulses increment a counter.");
}

void loop() {
    noInterrupts();
    uint16_t snapshot = interruptCount;
    interrupts();

    if (snapshot != lastReportedCount) {
        lastReportedCount = snapshot;
        Serial.print("interrupt count: ");
        Serial.println(snapshot);
    }
}
