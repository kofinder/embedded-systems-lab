#include <Arduino.h>

void setup() {
    Serial.begin(9600);
    uint8_t value = 0;
    bitWrite(value, 7, 1);
    bitWrite(value, 2, 1);
    Serial.print("value: "); Serial.println(value, BIN);
    Serial.print("bit 7: "); Serial.println(bitRead(value, 7));
    Serial.print("bit(2) mask: "); Serial.println(bit(2), BIN);
    bitClear(value, 7);
    Serial.print("after clear: "); Serial.println(value, BIN);
}

void loop() {}
