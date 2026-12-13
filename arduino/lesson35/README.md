# Lesson 35: External interrupts

Compiles an external-interrupt example on Uno pin 2. To trigger it, connect D2 briefly to GND with a jumper; without a signal source, no event is expected. Keep ISRs short and do not print from them.

From the project root:

```sh
make build LESSON=lesson35
make run LESSON=lesson35
```

Or from this folder:

```sh
make build
make run
```
