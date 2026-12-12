#include <Arduino.h>

void setup() {
    Serial.begin(9600);


    char statusCode = 'A';
    char cMessage[] = "Hello, Arduino!";
    String arduinoString = "Arduino String";

    arduinoString += " - Concatenated";

    Serial.print("char statusCode: ");
    Serial.println(statusCode);
    Serial.print("char array cMessage: ");
    Serial.println(cMessage);
    Serial.print("String arduinoString: ");
    Serial.println(arduinoString);  


    Serial.println("String section completed");
}

void loop() {
}
