#include <Arduino.h>

const uint8_t interruptPin = 2;
volatile bool interruptSeen = false;

void onFallingEdge() {
    interruptSeen = true;
}

void setup() {
    Serial.begin(9600);
    pinMode(interruptPin, INPUT_PULLUP);
    attachInterrupt(digitalPinToInterrupt(interruptPin), onFallingEdge, FALLING);
    Serial.println("Interrupt ready. D2-to-GND signal required to trigger it.");
}

void loop() {
    if (interruptSeen) {
        noInterrupts();
        interruptSeen = false;
        interrupts();
        Serial.println("Falling-edge interrupt received");
    }
}
