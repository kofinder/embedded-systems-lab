#include <Arduino.h>


enum class RunState : uint8_t {
    Stopped,
    Blinking
};

struct BlinkController {
    RunState state;
    unsigned long intervalMs;
    unsigned long previousMillis;
    bool ledOn;
};


BlinkController controller = {
    RunState::Stopped,
    500UL,
    0UL,
    false
};


const unsigned long minimumIntervalMs = 100UL;
const unsigned long maximumIntervalMs = 2000UL;
const unsigned long intervalStepMs = 100UL;


void printHelp();
void printInterval();
void handleCommand(char command);
void updateBlink();

void setup() {
    Serial.begin(9600);
    pinMode(LED_BUILTIN, OUTPUT);
    digitalWrite(LED_BUILTIN, LOW);

    printHelp();
}

void loop() {
    while (Serial.available() > 0) {
        int incomingByte = Serial.read();

        if (incomingByte < 0) {
            continue;
        }

        char command = static_cast<char>(incomingByte);

        if (command != '\r' && command != '\n') {
            handleCommand(command);
        }
    }

    updateBlink();
}


void printHelp() {
    Serial.println("Commands:");
    Serial.println("  s - start blinking");
    Serial.println("  p - stop and turn LED off");
    Serial.println("  + - blink faster");
    Serial.println("  - - blink slower");
    Serial.println("  ? - show help");
    printInterval();
}

void printInterval() {
    Serial.print("Interval: ");
    Serial.print(controller.intervalMs);
    Serial.println(" ms");
}

void handleCommand(char command) {
    switch (command) {
        case 's':
            controller.state = RunState::Blinking;
            controller.previousMillis = millis();
            Serial.println("Blinking started");
            break;

        case 'p':
            controller.state = RunState::Stopped;
            controller.ledOn = false;
            digitalWrite(LED_BUILTIN, LOW);
            Serial.println("Stopped; LED is off");
            break;

        case '+':
            if (controller.intervalMs > minimumIntervalMs) {
                controller.intervalMs -= intervalStepMs;
            }
            printInterval();
            break;

        case '-':
            if (controller.intervalMs < maximumIntervalMs) {
                controller.intervalMs += intervalStepMs;
            }
            printInterval();
            break;

        case '?':
            printHelp();
            break;

        default:
            Serial.print("Unknown command: ");
            Serial.println(command);
            break;
    }
}

void updateBlink() {
    if (controller.state != RunState::Blinking) {
        return;
    }
    unsigned long currentMillis = millis();
    if (currentMillis - controller.previousMillis >= controller.intervalMs) {
        controller.previousMillis = currentMillis;
        controller.ledOn = !controller.ledOn;
        digitalWrite(LED_BUILTIN, controller.ledOn);

        Serial.print("LED: ");
        Serial.println(controller.ledOn);
    }
}