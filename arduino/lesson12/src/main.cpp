#include <Arduino.h>

int add(int left, int right);
float calculateArea(float left, float right);

void setup() {
    Serial.begin(9600);

    int sum = add(5, 10);
    Serial.print("Sum: ");
    Serial.println(sum);

    float area = calculateArea(5.0, 10.0);
    Serial.print("Area: ");
    Serial.println(area);

    Serial.println("Function calls completed");
}

void loop() {
}


int add(int left, int right) {
    return left + right;
}

float calculateArea(float left, float right) {
    return (left + right) / 2.0f;
}