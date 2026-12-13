#include <Arduino.h>
#include <string.h>

const size_t bufferSize = 16;
char lineBuffer[bufferSize];
size_t lineLength = 0;
bool droppingLongLine = false;

void handleLine(const char* line) {
    if (strcmp(line, "help") == 0) {
        Serial.println("Commands: help, status, start, stop");
    } else if (strcmp(line, "status") == 0) {
        Serial.println("Status: ready");
    } else if (strcmp(line, "start") == 0) {
        Serial.println("Start requested");
    } else if (strcmp(line, "stop") == 0) {
        Serial.println("Stop requested");
    } else {
        Serial.print("Unknown line: ");
        Serial.println(line);
    }
}

void setup() {
    Serial.begin(9600);
    Serial.println("Type help, status, start, or stop; press Enter.");
}

void loop() {
    while (Serial.available() > 0) {
        int incoming = Serial.read();
        if (incoming < 0) continue;

        char value = static_cast<char>(incoming);
        if (value == '\r') continue;

        if (value == '\n') {
            if (!droppingLongLine) {
                lineBuffer[lineLength] = '\0';
                if (lineLength > 0) handleLine(lineBuffer);
            } else {
                Serial.println("Input line was too long; discarded.");
            }
            lineLength = 0;
            droppingLongLine = false;
            continue;
        }

        if (!droppingLongLine) {
            if (lineLength < bufferSize - 1) {
                lineBuffer[lineLength++] = value;
            } else {
                droppingLongLine = true;
            }
        }
    }
}
