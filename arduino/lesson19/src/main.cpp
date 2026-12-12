#include <Arduino.h>

const unsigned long intervalMs = 500UL;
unsigned long previousMillis = 0;
bool leadState = false;

void setup() {
    pinMode(LED_BUILTIN, OUTPUT);
    Serial.begin(9600);
}

void loop() {

    unsigned long currentMillis = millis();

    if(currentMillis - previousMillis >= intervalMs) {
        previousMillis = currentMillis;
        leadState = !leadState;

        digitalWrite(LED_BUILTIN, leadState);

        Serial.print("LED state (0=off, 1=on) ==:> ");
        Serial.println(leadState);
    }
}
