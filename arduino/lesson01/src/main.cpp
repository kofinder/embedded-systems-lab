#include <Arduino.h>

void setup() {
    Serial.begin(9600);
    Serial.println("setup() ran");
}

void loop() {
    Serial.println("English: Hello");
    Serial.println("ไทย: สวัสดี");
    Serial.println("မြန်မာ: မင်္ဂလာပါ");
    delay(1000);
}
