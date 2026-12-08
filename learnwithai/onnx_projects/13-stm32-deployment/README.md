# Project 13 — Physical robot deployment — safe STM32 LED bench

## Scope and safety
Linux runs ONNX; STM32F429I-DISCOVERY receives an educational LED command over UART. This project is deliberately limited to the on-board green LD3 (PG13), no motors, relays, power electronics or actual robot actuators. STM32 does not run the desktop ONNX Runtime. The host's ONNX score is thresholded to ASCII `0`/`1`. MCU starts OFF, invalid bytes force OFF, and no valid byte for 500 ms forces OFF. This is a software communication timeout, not a certified emergency stop or hardware watchdog. Do not adapt this protocol directly to motors.

## 1. Dry run — no hardware
```bash
./run.sh
```
Expected LED 0 for inputs 0 and .25, LED 1 for .75 and 1; PASS. Host never opens serial in dry run.

## 2. Upload STM32 firmware
Use your existing PlatformIO setup and ST-LINK USB cable. Back up current board firmware source first. Connect only the board (no motor power). In VS Code open `firmware/`, or:
```bash
cd firmware
pio run
pio run -t upload
cd ..
```
If `pio` is not on PATH, use the VS Code PlatformIO terminal or `~/.platformio/penv/bin/pio`. Firmware uses USART1 PA9 TX / PA10 RX, 115200 8N1, green LED PG13. Leave the USER USB port unused.

## 3. Establish serial link
Some DISC1 board revisions have an ST-LINK virtual COM port wired to USART1; older DISCO boards may not. Check the exact PCB revision and solder-bridge routing using your board's user manual. Do not bridge pads blindly. Run `ls /dev/serial/by-id/` or `ls /dev/ttyACM* /dev/ttyUSB*` and identify your adapter. If the on-board VCP is already connected, use it and do not attach another transmitter.

If no VCP is available, use a **3.3 V logic USB-to-UART** adapter only, with power disconnected while wiring. Cross TX/RX, common ground, no VCC connection; the STM32 is powered through ST-LINK USB. Verify PA9/PA10 header labels and board routing first:

| Adapter | STM32 |
|---|---|
| TX (3.3 V logic) | PA10 (USART1 RX) |
| RX (3.3 V logic) | PA9 (USART1 TX) |
| GND | GND |
| VCC / 5V / 3V3 | NOT CONNECTED |

Do not use RS-232 voltage levels or 5 V logic. Close serial monitors before opening the host app. For permission errors, check `ls -l /dev/ttyACM0` (substitute device); Ubuntu typically uses dialout: `sudo usermod -aG dialout "$USER"`, then log out and in. Do not chmod serial devices globally.

## 4. Test LED (replace device with actual path)
```bash
./build/led_host --serial /dev/ttyACM0 1
./build/led_host --serial /dev/ttyACM0 0
```
First command lights green for about 2 seconds and sends OFF. Second remains OFF. If host exits early or cable is disconnected, LED should go OFF within ~500 ms after the last valid byte while the board remains powered. Host reports transmission only; this simple protocol has no acknowledgement. Inspect board visually. Do not connect actuators. For real robot deployment design an independent safety controller, authenticated/framed commands where relevant, hardware enable, limits, watchdog, emergency stop and staged validation.

References: https://github.com/STMicroelectronics/32f429idiscovery-bsp and https://nuttx.apache.org/docs/latest/platforms/arm/stm32f4/boards/stm32f429i-disco/index.html
