#include <Arduino.h>

void printBinary(const char* label, uint8_t value) {
    Serial.print(label);
    Serial.print(" = ");
    Serial.println(value, BIN);
}

void setup() {
    Serial.begin(9600);

    const uint8_t left = 0b10101010;
    const uint8_t right = 0b00001111;

    printBinary("left", left);
    printBinary("right", right);
    printBinary("left & right", left & right);
    printBinary("left | right", left | right);
    printBinary("left ^ right", left ^ right);
    printBinary("left << 1", static_cast<uint8_t>(left << 1));
    printBinary("left >> 1", static_cast<uint8_t>(left >> 1));
}

void loop() {
}
