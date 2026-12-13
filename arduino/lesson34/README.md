# Lesson 34: Robust serial line parser

Uses a bounded C-string buffer, null terminator, and strcmp(). Overlong lines are discarded instead of writing beyond the buffer. Set the serial monitor line ending to Newline or Both NL & CR.

From the project root:

```sh
make build LESSON=lesson34
make run LESSON=lesson34
```

Or from this folder:

```sh
make build
make run
```
