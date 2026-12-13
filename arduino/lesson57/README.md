# Lesson 57: Random number APIs and repeatability

random() returns pseudo-random values; the upper bound is exclusive. A fixed seed supports repeatable learning. Unconnected analog pins are not a dependable entropy source, and random() is not cryptographic.

From the project root:

```sh
make build LESSON=lesson57
make run LESSON=lesson57
```

Or from this folder: `make build` and `make run`.
