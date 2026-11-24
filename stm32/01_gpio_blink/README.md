# Lab 01 · Alternating LEDs

The loop drives LD3 green and LD4 red in opposite states. After each change, `HAL_Delay(1000)` holds that state for one second. No external wiring is needed.

Open this folder in VS Code and open a PlatformIO terminal here. Build with the board disconnected if desired.

```bash
pio run -t clean
pio run -e disco_f429zi
```

Connect the board through ST-LINK, then upload. This replaces the program in flash.

```bash
pio run -e disco_f429zi -t upload
```

**Board check.** Watch for green, then red, then green again. Each LED completes a cycle in about two seconds. The archive contains a prior ELF and BIN for this lab. The commands above rebuild from source.

**Debug configuration.** The supplied `debug_builtin = -00 -g3` line is an unrecognized option. To request unoptimized debugging, use `debug_build_flags = -O0 -g3` (capital O, then zero) in the environment section.

[Board pins and terminology](../README.md)
