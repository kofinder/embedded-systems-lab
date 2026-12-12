#include <Arduino.h>
 



void setup() {
    Serial.begin(9600);

    int value = 42;

    int* valuePtr = &value;
    int& valueRef = value;

    Serial.print("Original Value: ");
    Serial.println(value);
    Serial.print("Value via Pointer: ");
    Serial.println(*valuePtr);
    Serial.print("Value via Reference: ");
    Serial.println(valueRef);

    *valuePtr = 100;
    Serial.print("Updated Value via Pointer: ");
    Serial.println(value);

    valueRef = 200;
    Serial.print("Updated Value via Reference: ");
    Serial.println(value);


    Serial.println("Pointer and Reference section completed");
}




void loop() {
}
