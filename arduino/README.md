# Arduino Uno board setup

**Status — board setup only.** This folder has no sketch or PlatformIO project. For a **classic Uno R3 with an ATmega328P**, you can test the board using the example supplied with Arduino IDE.

1. Connect the Uno with a USB data cable. In Arduino IDE select **Arduino Uno** from the **Arduino AVR Boards** package and choose the port that appears when you connect it. If your board says Uno R4, select its matching R4 board and package.
2. Open **File → Examples → 01.Basics → Blink**. Click **Verify** to compile, then **Upload** to flash the board.
3. Watch the onboard **L** LED turn on and off about once per second per state. No jumper wires are needed.

For a future PlatformIO Uno R3 project, select board ID `uno` and framework `arduino`. From that project's folder, `pio run` builds and `pio run -t upload` flashes the sketch.

| Term | Meaning on the Uno R3 |
| --- | --- |
| AVR / ATmega328P | AVR is the processor architecture. ATmega328P is the MCU that runs the sketch. |
| Sketch | An Arduino program. `setup()` runs once after reset and `loop()` repeats. |
| Bootloader | Firmware that receives the compiled sketch during a normal USB upload. |
| LED_BUILTIN | Board-defined pin name for the L LED, digital pin 13 on the classic Uno. |
| Digital pin / analog input | A digital read reports HIGH or LOW. An analog input uses the ADC (analog-to-digital converter) to measure a voltage as a number. |

[Arduino Uno R3 reference](https://docs.arduino.cc/hardware/uno-rev3/)
