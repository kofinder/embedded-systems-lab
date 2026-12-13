#include <Arduino.h>

void setup() {
    Serial.begin(9600);
    const char characters[] = {'A', '7', '?'};
    for (uint8_t i = 0; i < sizeof(characters); ++i) {
        char c = characters[i];
        Serial.print(c);
        Serial.print(" alpha="); Serial.print(isAlpha(c));
        Serial.print(" digit="); Serial.print(isDigit(c));
        Serial.print(" alnum="); Serial.println(isAlphaNumeric(c));
    }
    Serial.print("uppercase of 'q': "); Serial.println(toUpperCase('q'));
}

void loop() {}
