#include <Arduino.h>

#define COURSE_LABEL "Language Reference"
#define DOUBLE_VALUE(x) ((x) * 2)

constexpr int baseValue = 21;

void setup() {
    Serial.begin(9600);
    Serial.println(COURSE_LABEL);
    Serial.print("macro result: ");
    Serial.println(DOUBLE_VALUE(baseValue));
    // Parentheses in the macro help preserve expression grouping.
    /* This is a block comment.
       It can span more than one line. */
}

void loop() {}
