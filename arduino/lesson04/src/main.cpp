#include <Arduino.h>

void setup() {
    const int serialBaudRate = 9600;
    constexpr int itemsPerBox = 12;
    constexpr int boxCount = 5;
    constexpr int totalItems = itemsPerBox * boxCount;


    int currentItems = 10;
    currentItems = currentItems + 5;


    Serial.begin(serialBaudRate);
    Serial.print("Current Items: ");
    Serial.println(currentItems);
    Serial.print("Items Per Box: ");
    Serial.println(itemsPerBox);
    Serial.print("Box Count: ");
    Serial.println(boxCount);
    Serial.print("Total Items: ");
    Serial.println(totalItems);

    Serial.println("************** Lesson 04: Variables and Constants - const & constexpr ************");
}

void loop() {
}
