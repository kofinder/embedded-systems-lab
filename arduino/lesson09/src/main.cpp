#include <Arduino.h>


void setup() {
    Serial.begin(9600);

    for(int i = 0; i < 10; i++) {
        Serial.print("Iteration: ");
        Serial.println(i);
    }

    Serial.println("For loop completed");
}

void loop() {
}
