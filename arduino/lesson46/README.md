# Lesson 46: PROGMEM and flash-resident text

AVR-specific memory lesson. PROGMEM stores constant data in program flash; pgm_read_byte() reads a byte. The Uno has limited SRAM, but flash access uses special AVR helpers.

From the project root:

```sh
make build LESSON=lesson46
make run LESSON=lesson46
```

Or from this folder: `make build` and `make run`.
