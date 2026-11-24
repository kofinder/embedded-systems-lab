# ESP32 development board

**Status — board setup only.** This folder has no firmware or PlatformIO configuration. The board model printed on your kit determines which target to select for a future project.

1. Read the module and board markings. In PlatformIO’s project wizard, select the matching ESP32 board and your intended framework. A module marking alone may be shared by several development boards.
2. In a PlatformIO terminal, run `pio device list`, connect the board with a USB data cable, then run the command again. On Ubuntu, the new port may be `/dev/ttyUSB0` or `/dev/ttyACM0`.
3. Once you have a project with a `platformio.ini` and source, open **that project folder** and run `pio run`, then `pio run -t upload`. For firmware using `Serial.begin(115200)`, run `pio device monitor -b 115200`. Press Ctrl+C to exit.

| Term | Meaning |
| --- | --- |
| SoC / module / board | The system-on-chip contains the processor and peripherals. The module packages the chip and supporting parts. The development board exposes pins and USB connectivity. |
| GPIO | Numbered digital pin. Check the pinout for your exact board before choosing a pin. |
| UART / baud rate | A serial interface and its signaling speed. The terminal and firmware must use the same speed. |
| BOOT / EN | On a classic ESP32 DevKit, BOOT selects download mode when held during reset. EN resets the chip when pulled low. |
| Arduino core / ESP-IDF | Two framework choices. Arduino provides APIs such as `Serial`; ESP-IDF is Espressif’s development framework. |

[Espressif serial connection guide](https://docs.espressif.com/projects/esp-idf/en/stable/esp32/get-started/establish-serial-connection.html)
