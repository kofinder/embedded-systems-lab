# Embedded systems lab

Start with **STM32 lab 01** to check your USB connection, build firmware, and see it run on the Discovery board. Each numbered STM32 folder is a separate PlatformIO project.

| Folder | What you can do with this archive |
| --- | --- |
| [STM32 lab 01](stm32/01_gpio_blink/README.md) | Build and upload alternating green and red LEDs. The archive includes an earlier firmware build. |
| [STM32 lab 02](stm32/02_gpio_button/README.md) | Build the button-polling example. Check the SysTick note before testing button response. |
| [STM32 lab 03](stm32/03_button_interrupt/README.md) | Preview the external interrupt lesson. Its entry point is a stub. |
| [ESP32](esp32/README.md) | Identify and connect your development board. Firmware project pending. |
| [Arduino Uno](arduino/README.md) | Check the board using the IDE’s built-in Blink example. Firmware project pending. |
| [Common](common/README.md) and [robotics](robotics/README.md) | Reference folders for future shared code and robot projects. |

## First build in VS Code

1. Extract the ZIP. Install the **PlatformIO IDE** extension in VS Code and let it finish its first-time setup.
2. Open the extracted `embedded-systems-lab` folder. From the PlatformIO sidebar, open a PlatformIO Core CLI terminal. The first build needs internet access to fetch the STM32 framework and compiler.
3. Run these commands from the folder containing this README. Cleaning first removes cached output shipped in the archive.

```bash
cd stm32/01_gpio_blink
pio run -t clean
pio run -e disco_f429zi
```

4. Connect the Discovery board’s **ST-LINK USB** connector to the computer with a data cable. Upload the firmware with the following command. Execution starts after upload. Green and red should alternate every second.

```bash
pio run -e disco_f429zi -t upload
```

For the VS Code Build, Upload, and Debug buttons, open the **numbered lab folder** containing its own `platformio.ini`. See the [STM32 board guide](stm32/README.md) for pins and terminology.
