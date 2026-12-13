# Lesson 58: Stream timeouts and bounded reads

Shows Stream timeout configuration and readBytesUntil() with a fixed buffer and explicit terminator. This call can block until the terminator, buffer limit, or timeout; the buffer is kept null-terminated.

From the project root:

```sh
make build LESSON=lesson58
make run LESSON=lesson58
```

Or from this folder: `make build` and `make run`.
