#include <Arduino.h>

const uint8_t inputPin = 2;

void setup() {
    Serial.begin(9600);
    pinMode(LED_BUILTIN, OUTPUT);
    pinMode(inputPin, INPUT_PULLUP);
    Serial.println("D2 uses its internal pull-up; unconnected normally reads HIGH.");
}

void loop() {
    int inputState = digitalRead(inputPin);
    digitalWrite(LED_BUILTIN, inputState == LOW ? HIGH : LOW);
    Serial.print("D2 state: "); Serial.println(inputState);
    delay(500);
}
