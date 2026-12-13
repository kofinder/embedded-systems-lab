#include <Arduino.h>

const uint8_t pulseInputPin = 4;
const uint8_t dataPin = 5;
const uint8_t clockPin = 6;

void setup() {
    Serial.begin(9600);
    pinMode(pulseInputPin, INPUT_PULLUP);
    pinMode(dataPin, OUTPUT);
    pinMode(clockPin, OUTPUT);
    unsigned long width = pulseIn(pulseInputPin, LOW, 5000UL);
    Serial.print("pulseIn width (0 means timeout): "); Serial.println(width);
    shiftOut(dataPin, clockPin, MSBFIRST, 0x3C);
    Serial.println("shiftOut transmitted one byte; a receiver is needed to observe it.");
}

void loop() {}
