# Lesson 36: Interrupt data, volatile, and atomic access

volatile tells the compiler the ISR can change the counter. Since a 16-bit value is not read atomically on an 8-bit AVR, interrupts are briefly disabled while taking a snapshot. A D2-to-GND jumper pulse is needed to demonstrate events.

From the project root:

```sh
make build LESSON=lesson36
make run LESSON=lesson36
```

Or from this folder:

```sh
make build
make run
```
