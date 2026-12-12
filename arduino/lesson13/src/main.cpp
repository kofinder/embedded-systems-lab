#include <Arduino.h>

void setup() {
    Serial.begin(9600);

    const int readingCount = 5;
    int readings[readingCount] = {12, 18, 25, 31, 42};

    readings[2] = 15; // Update the first reading

    for (int i = 0; i < readingCount; i++) {
        Serial.print("Reading ");
        Serial.print(i);
        Serial.print(": ");
        Serial.println(readings[i]);
    }

    Serial.println("Array section completed");
}

void loop() {
}
