## Build and Validation

From the project root directory, run:

```bash
pio run
```

To clean previous build artifacts:

```bash
pio run -t clean
```

To build and upload firmware:

```bash
pio run -t upload
```

Used HAL_GPIO_ReadPin() to read the USER button.



Used HAL_GPIO_WritePin() to control the LEDs.



Implemented if/else logic to select LED states.

# Terminology

Term	Meaning
GPIO	General Purpose Input/Output
EXTI	External Interrupt/Event Controller
NVIC	Nested Vectored Interrupt Controller
IRQ	Interrupt Request
ISR	Interrupt Service Routine
Rising edge	Signal transition LOW → HIGH
Falling edge	Signal transition HIGH → LOW
Debouncing	Filtering unwanted electrical transitions caused by a mechanical switch
