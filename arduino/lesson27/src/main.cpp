#include <Arduino.h>

void setup() {
    Serial.begin(9600);

    uint8_t flags = 0;
    bitSet(flags, 2);
    bitSet(flags, 5);

    Serial.print("after bitSet: "); Serial.println(flags, BIN);
    Serial.print("bitRead(flags, 2): "); Serial.println(bitRead(flags, 2));

    bitClear(flags, 2);
    Serial.print("after bitClear: "); Serial.println(flags, BIN);

    bitWrite(flags, 0, 1);
    Serial.print("after bitWrite: "); Serial.println(flags, BIN);
    Serial.print("bit(3): "); Serial.println(bit(3), BIN);
}

void loop() {
}
