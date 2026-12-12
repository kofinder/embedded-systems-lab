#include <Arduino.h>


enum class SystemState : uint8_t {
    IDLE = 0,
    RUNNING = 1,
    PAUSED = 2,
    ERROR = 3
};


void setup() {
    Serial.begin(9600);

    SystemState currentState = SystemState::IDLE;
    Serial.print("Current State: ");
    Serial.println(static_cast<uint8_t>(currentState));

    switch (currentState) {
        case SystemState::IDLE:
            Serial.println("IDLE");
            break;
        case SystemState::RUNNING:
            Serial.println("RUNNING");
            break;
        case SystemState::PAUSED:
            Serial.println("PAUSED");
            break;
        case SystemState::ERROR:
            Serial.println("ERROR");
            break;
        default:
            Serial.println("Unknown State");
            break;
    }

    Serial.print("Current State: ");
    switch (currentState) {
        case SystemState::IDLE:
            Serial.println("IDLE");
            break;
        case SystemState::RUNNING:
            Serial.println("RUNNING");
            break;
        case SystemState::PAUSED:
            Serial.println("PAUSED");
            break;
        case SystemState::ERROR:
            Serial.println("ERROR");
            break;
        default:
            Serial.println("Unknown State");
            break;
    }

    Serial.println("Enum section completed");
}

void loop() {
}
