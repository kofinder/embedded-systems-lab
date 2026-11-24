# Lab 03 · USER button external interrupt

**Status — placeholder.** The current `src/main.cpp` returns immediately. It contains no GPIO setup, interrupt handler or LED logic. Use [lab 02](../02_gpio_button/README.md) for the existing button exercise.

To compile the skeleton, open a PlatformIO terminal in this folder and run `pio run -e disco_f429zi`. The configuration spells `build_type` as `buidd_type`. Correct the key to `build_type = debug` when preparing the debug build.

| Term | How it applies to a future B1 exercise |
| --- | --- |
| EXTI | External interrupt/event controller. PA0 can supply an edge to EXTI line 0. |
| Rising / falling edge | On B1, pressing produces a LOW-to-HIGH transition and releasing produces HIGH-to-LOW. |
| NVIC | Nested Vectored Interrupt Controller. It enables and prioritizes interrupt requests for the CPU. |
| IRQ / ISR | An interrupt request signals the CPU. An interrupt service routine handles it, for example `EXTI0_IRQHandler`. |
| Debouncing | Filtering rapid transitions from a mechanical switch so one press counts once. |

[STM32 board guide](../README.md)
