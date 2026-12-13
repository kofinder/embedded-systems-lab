#include <Arduino.h>

void printByte(const char* label, uint8_t value) {
    Serial.print(label); Serial.print(" = 0b"); Serial.println(value, BIN);
}

void setup() {
    Serial.begin(9600);
    uint8_t flags = 0b00000000;
    const uint8_t readyMask = 1U << 0;
    const uint8_t errorMask = 1U << 3;
    flags |= readyMask;
    printByte("ready set", flags);
    flags |= errorMask;
    printByte("both flags set", flags);
    flags &= static_cast<uint8_t>(~errorMask);
    printByte("error cleared", flags);
    Serial.print("ready flag active: "); Serial.println((flags & readyMask) != 0);
}

void loop() {}
