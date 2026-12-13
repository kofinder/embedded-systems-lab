#include <Arduino.h>

void setup() {
    Serial.begin(9600);

    const unsigned int value = 255;
    Serial.print("decimal: "); Serial.println(value, DEC);
    Serial.print("hex: "); Serial.println(value, HEX);
    Serial.print("binary: "); Serial.println(value, BIN);
    Serial.print("float, 2 decimals: "); Serial.println(3.14159f, 2);

    Serial.print("print(65) writes digits: ");
    Serial.println(65);
    Serial.print("write(65) writes byte as character: ");
    Serial.write(static_cast<uint8_t>(65));
    Serial.println();
}

void loop() {
}
