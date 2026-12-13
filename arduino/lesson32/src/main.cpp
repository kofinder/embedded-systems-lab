#include <Arduino.h>

void setup() {
    Serial.begin(9600);
    Serial.println("Type a character and press Enter.");
}

void loop() {
    if (Serial.available() > 0) {
        int nextByte = Serial.peek();
        int receivedByte = Serial.read();

        Serial.print("peek saw byte: ");
        Serial.println(nextByte);
        Serial.print("read consumed byte: ");
        Serial.println(receivedByte);
        Serial.print("as character: ");
        Serial.write(static_cast<uint8_t>(receivedByte));
        Serial.println();
    }
}
