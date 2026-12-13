# Lesson 48: ADC reference and analogRead limits

The classic Uno ADC returns 10-bit readings. DEFAULT uses the board supply as the reference. With no signal connected, A0 floats, so its value is not a valid measurement. Other reference options are board-specific.

From the project root:

```sh
make build LESSON=lesson48
make run LESSON=lesson48
```

Or from this folder: `make build` and `make run`.
