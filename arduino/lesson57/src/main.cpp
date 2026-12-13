#include <Arduino.h>

void setup() {
    Serial.begin(9600);
    randomSeed(1234UL);
}

void loop() {
    long die = random(1, 7);
    long percent = random(0, 101);
    Serial.print("die: "); Serial.print(die);
    Serial.print("  percent: "); Serial.println(percent);
    delay(1000);
}
