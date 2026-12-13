# Lesson 59: Interrupt lifecycle and safe handlers

Uses attachInterrupt(), digitalPinToInterrupt(), and detachInterrupt(). Keep ISR work short; set a volatile flag and handle printing in loop(). Triggering the event requires a D2-to-GND jumper.

From the project root:

```sh
make build LESSON=lesson59
make run LESSON=lesson59
```

Or from this folder: `make build` and `make run`.
