#include <Arduino.h>

char line[20];

void setup() {
    Serial.begin(9600);
    Serial.setTimeout(3000);
    Serial.println("Type a short line and press Enter:");
}

void loop() {
    if (Serial.available() > 0) {
        size_t count = Serial.readBytesUntil('\n', line, sizeof(line) - 1);
        line[count] = '\0';
        Serial.print("received characters: "); Serial.println(count);
        Serial.print("line: "); Serial.println(line);
        Serial.println("Enter the next line:");
    }
}
