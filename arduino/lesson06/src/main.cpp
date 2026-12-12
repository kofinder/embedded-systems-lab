#include <Arduino.h>

void setup() {
    Serial.begin(9600);

    int a = 7;
    int b = 2;

    int sum = a + b;
    int product = a * b;
    int wholeDivision = a / b;
    int remainder = a % b;

    float floatDivision = static_cast<float>(a) / static_cast<float>(b);
    int truncatedValue = static_cast<int>(3.8f);


    Serial.print("Sum: ");
    Serial.println(sum);
    Serial.print("Product: ");
    Serial.println(product);
    Serial.print("Whole Division: ");
    Serial.println(wholeDivision);
    Serial.print("Remainder: ");
    Serial.println(remainder);
    Serial.print("Float Division: ");
    Serial.println(floatDivision);
    Serial.print("Truncated Value: ");
    Serial.println(truncatedValue);


    Serial.println("************** Lesson 06: Arithmetic Operations ************");
}

void loop() {

}
