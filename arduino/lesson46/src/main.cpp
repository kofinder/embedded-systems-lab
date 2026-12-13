#include <Arduino.h>
#include <avr/pgmspace.h>

const char courseText[] PROGMEM = "Stored in program flash";

void setup() {
    Serial.begin(9600);
    Serial.println(F("The F() macro keeps this literal in flash on AVR."));
    char character = static_cast<char>(pgm_read_byte(&courseText[0]));
    Serial.print("First character from PROGMEM: ");
    Serial.println(character);
}

void loop() {}
