#include <Arduino.h>

void setup() {
    Serial.begin(9600);
    int temperature = 28;
    bool enabled = true;
    bool inRange = temperature >= 20 && temperature <= 30;
    bool shouldReport = enabled && inRange;
    bool blocked = !enabled || temperature < 0;
    Serial.print("inRange: "); Serial.println(inRange);
    Serial.print("shouldReport: "); Serial.println(shouldReport);
    Serial.print("blocked: "); Serial.println(blocked);
    Serial.print("5 == 5: "); Serial.println(5 == 5);
    Serial.print("5 != 5: "); Serial.println(5 != 5);
}

void loop() {}
