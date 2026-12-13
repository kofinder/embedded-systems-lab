#include <Arduino.h>
#include <SPI.h>

const uint8_t chipSelectPin = 10;

void setup() {
    Serial.begin(9600);
    pinMode(chipSelectPin, OUTPUT);
    digitalWrite(chipSelectPin, HIGH);
    SPI.begin();

    SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE0));
    digitalWrite(chipSelectPin, LOW);
    uint8_t received = SPI.transfer(0x55);
    digitalWrite(chipSelectPin, HIGH);
    SPI.endTransaction();

    Serial.print("Sent 0x55; received 0x");
    Serial.println(received, HEX);
    Serial.println("Without an SPI slave, received data is not meaningful.");
}

void loop() {
}
