#include <Arduino.h>

void setup() {
    Serial.begin(9600);

    int itemCount = 10;
    float itemPrice = 5.99;
    bool isAvailable = true;
    char status = 'A';
    
    Serial.print("Item Count: ");
    Serial.println(itemCount);
    Serial.print("Item Price: ");
    Serial.println(itemPrice);
    Serial.print("Is Available: ");
    Serial.println(isAvailable);
    Serial.print("Status: ");
    Serial.println(status);

    Serial.println("************** Lesson 03: Digital output and the built-in LED ************");
}

void loop() {
}



