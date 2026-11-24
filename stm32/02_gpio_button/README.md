# Lab 02 · Poll the USER button

The main loop samples B1 on PA0, copies its state to green LD3, and holds red LD4 off. The source and PlatformIO configuration are included.

Open this folder in VS Code and open a PlatformIO terminal here. Build with the board disconnected if desired.

```bash
pio run -t clean
pio run -e disco_f429zi
```

Connect the board through ST-LINK, then upload. This replaces the program in flash.

```bash
pio run -e disco_f429zi -t upload
```

**Board check.** Hold B1 to turn green on and release it to turn green off. Red should stay off throughout. In GDB, pause after a pin read and inspect `buttonState` (0 or 1) and `loopCounter` (completed iterations).

**If the button stops responding.** This source calls `HAL_Init()` but omits the SysTick handler defined in lab 01. With the default STM32Cube time base and a startup file that routes unhandled interrupts to `Default_Handler`, the first timer tick can trap execution there. Pause execution and inspect the call stack. If this is the cause, add the following definition at file scope in `src/main.cpp`, rebuild and upload.

```cpp
extern "C" void SysTick_Handler()
{
    HAL_IncTick();
}
```

[Board pins and terminology](../README.md)
