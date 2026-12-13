#include <Arduino.h>
#include <Wire.h>
#include <SPI.h>

void setup() {
    Serial.begin(9600);
    Wire.begin();
    SPI.begin();
    Serial.println("Classic Uno R3 reference map:");
    Serial.println("UART/USB serial: available through the board USB interface");
    Serial.println("I2C: Wire API available; needs a peripheral for data exchange");
    Serial.println("SPI: SPI API available; needs a peripheral for data exchange");
    Serial.println("Wi-Fi: not built into classic Uno R3");
    Serial.println("Use a compatible shield or Wi-Fi-capable MCU for Wi-Fi APIs.");
}

void loop() {}
