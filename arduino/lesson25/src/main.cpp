#include <Arduino.h>

void setup() {
    Serial.begin(9600);

    const float degrees = 30.0f;
    const float radians = degrees * PI / 180.0f;

    Serial.print("degrees = "); Serial.println(degrees, 2);
    Serial.print("radians = "); Serial.println(radians, 4);
    Serial.print("sin = "); Serial.println(sin(radians), 4);
    Serial.print("cos = "); Serial.println(cos(radians), 4);
    Serial.print("tan = "); Serial.println(tan(radians), 4);
}

void loop() {
}
