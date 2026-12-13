#include <Arduino.h>

void setup() {
    Serial.begin(9600);
    int whole = 7;
    int divisor = 2;
    float exact = static_cast<float>(whole) / divisor;
    int truncated = static_cast<int>(3.9f);
    uint16_t sample = 512;
    Serial.print("integer division: "); Serial.println(whole / divisor);
    Serial.print("converted division: "); Serial.println(exact, 2);
    Serial.print("float to int truncates: "); Serial.println(truncated);
    Serial.print("sizeof(sample): "); Serial.println(sizeof(sample));
    Serial.print("sizeof(sample array): ");
    uint16_t samples[4] = {1, 2, 3, 4};
    Serial.println(sizeof(samples));
}

void loop() {}
