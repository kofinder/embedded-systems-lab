#include <Arduino.h>

const uint8_t eventPin = 2;
volatile bool eventPending = false;

void onEvent() {
    eventPending = true;
}

void setup() {
    Serial.begin(9600);
    pinMode(eventPin, INPUT_PULLUP);
    attachInterrupt(digitalPinToInterrupt(eventPin), onEvent, FALLING);
    Serial.println("D2-to-GND pulse triggers event; send 'd' to detach.");
}

void loop() {
    if (Serial.available() > 0) {
        char command = static_cast<char>(Serial.read());
        if (command == 'd') {
            detachInterrupt(digitalPinToInterrupt(eventPin));
            Serial.println("Interrupt detached");
        }
    }
    noInterrupts();
    bool hadEvent = eventPending;
    eventPending = false;
    interrupts();

    if (hadEvent) {
        Serial.println("Event handled in loop");
    }
}
