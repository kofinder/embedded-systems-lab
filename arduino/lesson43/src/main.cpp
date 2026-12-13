#include <Arduino.h>

struct Sample {
    int raw;
    bool valid;
};

void setup() {
    Serial.begin(9600);
    Sample sample = {512, true};
    Sample* samplePointer = &sample;
    Serial.print("dot access: "); Serial.println(sample.raw);
    Serial.print("arrow access: "); Serial.println(samplePointer->raw);
    Serial.print("equivalent dereference: "); Serial.println((*samplePointer).valid);
    samplePointer->raw = 700;
    Serial.print("updated original: "); Serial.println(sample.raw);
}

void loop() {}
