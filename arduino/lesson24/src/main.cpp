#include <Arduino.h>

void setup() {
    Serial.begin(9600);

    long rawValue = 1300;
    long boundedValue = constrain(rawValue, 0L, 1023L);
    long scaledValue = map(boundedValue, 0L, 1023L, 0L, 5000L);
    float volts = static_cast<float>(scaledValue) / 1000.0f;
    uint16_t sample = 512;

    Serial.print("abs(-37) = "); Serial.println(abs(-37));
    Serial.print("min(8, 3) = "); Serial.println(min(8, 3));
    Serial.print("max(8, 3) = "); Serial.println(max(8, 3));
    Serial.print("bounded = "); Serial.println(boundedValue);
    Serial.print("mapped millivolts = "); Serial.println(scaledValue);
    Serial.print("scaled volts = "); Serial.println(volts, 3);
    Serial.print("sizeof(sample) = "); Serial.println(sizeof(sample));
}

void loop() {
}
