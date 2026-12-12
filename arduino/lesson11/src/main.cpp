#include <Arduino.h>

void printTitle();

void setup() {
    Serial.begin(9600);

    Serial.println("Before the function call");
    printTitle();
    Serial.println("After the function call");
}

void loop() {
}


void printTitle() {
  Serial.println("Lesson 11: Using Functions");
}
