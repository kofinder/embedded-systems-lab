# STM32F429I-DISCOVERY board guide

The development board carries an STM32F429ZIT6 MCU and an ST-LINK debug probe. All three project configurations select the PlatformIO board ID `disco_f429zi` and the STM32Cube framework.

| Board marking | MCU pin | Use in these labs |
| --- | --- | --- |
| LD3, green | PG13 | Output. HIGH turns the LED on. |
| LD4, red | PG14 | Output. HIGH turns the LED on. |
| B1, USER | PA0 | Input. HIGH while pressed. |
| RESET | Reset input | Restarts the flashed program. |

## Connect and run

1. Use the USB connector marked ST-LINK. Leave the onboard ST-LINK jumpers in their factory position for programming the onboard MCU. The LEDs and button are already wired.
2. Open [01 blink](01_gpio_blink/README.md) or [02 button polling](02_gpio_button/README.md) in VS Code. Each lab guide gives commands to run inside that folder. [03 button interrupt](03_button_interrupt/README.md) is a placeholder.
3. Observe the board LEDs. These programs do not print serial messages. If a debug session stops at `main`, press F5 to continue. If upload cannot find ST-LINK, check the USB connector and cable, then check PlatformIO’s Linux udev rules.

## Terminology

| Term | Meaning in this lab |
| --- | --- |
| MCU / Cortex-M4 | The MCU is the STM32 chip. Cortex-M4 is its processor core. |
| GPIO / PG13 | General-purpose input/output. PG13 means port G, pin 13. |
| RCC | Reset and clock control. The setup code enables a port’s clock before using its pins. |
| HAL | Hardware abstraction layer. STM32Cube supplies functions such as `HAL_GPIO_WritePin()`. |
| SysTick | Core timer used by the default HAL time base. Lab 01 increments the HAL tick in its interrupt handler so delays can finish. |
| Polling | The main loop repeatedly reads a pin, as in lab 02. |
| ST-LINK / SWD | ST-LINK is the onboard probe. It programs and debugs the MCU through Serial Wire Debug. |
| GDB | Debugger used to pause execution, set breakpoints and inspect variables. |

[PlatformIO board reference](https://docs.platformio.org/en/latest/boards/ststm32/disco_f429zi.html) · [Linux device permissions](https://docs.platformio.org/en/latest/core/installation/udev-rules.html)
