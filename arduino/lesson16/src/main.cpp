#include <Arduino.h>

 
struct DeviceStatus {
    int uptimeSeoconds;
    float temperatureC;
    bool online;
    char mode;
};



void setup() {
    Serial.begin(9600);

    DeviceStatus device;
    device.uptimeSeoconds = 3600;
    device.temperatureC = 25.5;
    device.online = true;
    device.mode = 'A';

    Serial.print("Uptime (seconds): ");
    Serial.println(device.uptimeSeoconds);
    Serial.print("Temperature (C): ");
    Serial.println(device.temperatureC);
    Serial.print("Online: ");
    Serial.println(device.online ? "Yes" : "No");
    Serial.print("Mode: ");
    Serial.println(device.mode);

    Serial.println("Struct section completed");
}

void loop() {
}
