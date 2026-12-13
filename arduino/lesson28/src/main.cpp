#include <Arduino.h>

void setup() {
    Serial.begin(9600);

    const char input = 'g';
    const char digit = '7';

    Serial.print("isAlpha(input): "); Serial.println(isAlpha(input));
    Serial.print("isDigit(digit): "); Serial.println(isDigit(digit));
    Serial.print("isAlphaNumeric(input): "); Serial.println(isAlphaNumeric(input));
    Serial.print("toUpperCase(input): "); Serial.println(toUpperCase(input));
    Serial.print("isAscii(input): "); Serial.println(isAscii(input));
}

void loop() {
}
