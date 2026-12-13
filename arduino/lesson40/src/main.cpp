#include <Arduino.h>

#if defined(ARDUINO_ARCH_ESP32)
#include <WiFi.h>
#endif

void setup() {
    Serial.begin(9600);

#if defined(ARDUINO_ARCH_ESP32)
    Serial.println("This build targets an ESP32; WiFi.h is available.");
    Serial.print("WiFi status code: ");
    Serial.println(WiFi.status());
#else
    Serial.println("This classic Uno R3 build has no built-in Wi-Fi.");
    Serial.println("Use a Wi-Fi-capable board or compatible Wi-Fi hardware for WiFi APIs.");
#endif
}

void loop() {
}
