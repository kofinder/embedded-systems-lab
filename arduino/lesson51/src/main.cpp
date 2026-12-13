#include <Arduino.h>

void setup() {
    Serial.begin(9600);
    const float angleDegrees = 60.0f;
    const float angleRadians = angleDegrees * PI / 180.0f;
    Serial.print("sin(60 deg): "); Serial.println(sin(angleRadians), 5);
    Serial.print("cos(60 deg): "); Serial.println(cos(angleRadians), 5);
    Serial.print("tan(60 deg): "); Serial.println(tan(angleRadians), 5);
    Serial.println("Arduino trig functions take radians.");
}

void loop() {}
