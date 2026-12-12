#include <Arduino.h>


void setup() {
    Serial.begin(9600);


    char command = 'P';

    switch (command) {
        case 'P':
            Serial.println("Command: Print");
            break;
        case 'S':
            Serial.println("Command: Save");
            break;
        case 'L':
            Serial.println("Command: Load");
            break;
        default:
            Serial.println("Unknown command");
            break;
    }

    Serial.println("Switch statement completed");
}

void loop() {
}
