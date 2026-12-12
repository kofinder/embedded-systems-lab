#include <Arduino.h>

int globalCount = 100;

void setup() {
    Serial.begin(9600);

    int setupCount = 7;

    Serial.print("Setup Count: ");
    Serial.println(setupCount);
}

void loop() {

    int localLoopCount = 0;
    static int retainedLoopCount = 0;

    localLoopCount++;
    retainedLoopCount++;

    Serial.print("Global Count: ");
    Serial.println(globalCount);

    Serial.print("Local Loop Count: ");
    Serial.println(localLoopCount);
    Serial.print("Retained Loop Count: ");
    Serial.println(retainedLoopCount);

    delay(1000); // Delay for 1 second to avoid flooding the serial output

    Serial.println("************** Lesson 05: Variable Scope - Global, Local, and Static ************");
}
