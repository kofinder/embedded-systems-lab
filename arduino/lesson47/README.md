# Lesson 47: Digital I/O modes and internal pull-up

Uses INPUT_PULLUP and digitalRead(). With no external wire, D2 should normally read HIGH; touching the pin can disturb it. Connecting D2 to GND with a jumper makes a reliable LOW input. The built-in LED follows the input state.

From the project root:

```sh
make build LESSON=lesson47
make run LESSON=lesson47
```

Or from this folder: `make build` and `make run`.
