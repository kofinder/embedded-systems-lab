# Lesson 49: PWM resolution and output values

On the Uno, analogWrite() uses PWM values from 0 to 255 on supported pins. Pin 9 has PWM, but the onboard L LED is on pin 13; an external load or meter is needed to observe PWM physically.

From the project root:

```sh
make build LESSON=lesson49
make run LESSON=lesson49
```

Or from this folder: `make build` and `make run`.
