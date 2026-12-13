#include <Arduino.h>

const uint8_t tonePin = 8;
const uint8_t pulsePin = 4;
const uint8_t dataPin = 5;
const uint8_t clockPin = 6;

void setup() {
    Serial.begin(9600);
    pinMode(pulsePin, INPUT_PULLUP);
    pinMode(dataPin, INPUT_PULLUP);
    pinMode(clockPin, OUTPUT);

    tone(tonePin, 440, 200);
    delay(250);
    noTone(tonePin);

    unsigned long pulseWidth = pulseIn(pulsePin, LOW, 10000UL);
    Serial.print("pulseIn result (microseconds; 0 means timeout): ");
    Serial.println(pulseWidth);

    shiftOut(dataPin, clockPin, MSBFIRST, 0xA5);
    Serial.println("shiftOut sent 0xA5; a receiver is needed to observe it.");
}

void loop() {
}
