#include <Arduino.h>

void setup() {
    Serial.begin(9600);
    Serial.println("Classic Uno R3 USB serial example");
    Serial.println("The PC communicates through the board's USB-to-serial interface.");
}

void loop() {
    if (Serial.available() > 0) {
        int incoming = Serial.read();
        if (incoming >= 0) {
            Serial.print("Received byte value: ");
            Serial.println(incoming);
        }
    }
}
