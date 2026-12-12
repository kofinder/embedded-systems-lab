#include <Arduino.h>


void printHelp();
void handleCommand(char command);


void setup() {
    Serial.begin(9600);
    printHelp();
}

void loop() {
    while (Serial.available() > 0) {
        int incomingByte = Serial.read();

        if(incomingByte < 0) {
            continue;
        }

        char command = static_cast<char>(incomingByte);
        if(command !='\r' && command != '\n') {
            handleCommand(command);
        }
    }
    
}

void printHelp() {
    Serial.println("Commands:");
    Serial.println("  h or ? - show help");
    Serial.println("  s     - show status");
    Serial.println("  r     - request run");
}


void handleCommand(char command) {
    switch (command) {
        case 'h':
        case '?':
            printHelp();
            break;

        case 's':
            Serial.println("System status: ready");
            break;

        case 'r':
            Serial.println("Run requested");
            break;

        default:
            Serial.print("Unknown command: ");
            Serial.println(command);
            break;
    }

}
