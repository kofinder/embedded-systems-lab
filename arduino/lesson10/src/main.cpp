#include <Arduino.h>


void setup() {
    Serial.begin(9600);

    int count = 0;
    while (count < 3) {
        Serial.print("Count: ");
        Serial.println(count);
        count++;
    }
    Serial.println("While loop completed");

    int attempts = 0;
    do {
        Serial.print("Attempt: ");
        Serial.println(attempts);
        attempts++;
    } while (attempts < 3);

    Serial.println("Do-while loop completed");


    int value = 0;
    while (value < 5) {
        value++;

        if(value == 2) {
            Serial.println("Value is 2, skipping this iteration");
            continue;
        }

        if(value == 4) {
            Serial.println("Value is 4, breaking the loop");
            break;
        }

        Serial.print("Value: ");
        Serial.println(value);
    }

    Serial.println("Loop section completed");

}

void loop() {
}
