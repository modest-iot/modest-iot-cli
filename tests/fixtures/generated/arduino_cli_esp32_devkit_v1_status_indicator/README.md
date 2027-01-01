# Modest IoT Status Indicator

This Arduino CLI sketch uses Modest IoT Nano Framework `v2.1.0` on a DOIT ESP32
DEVKIT V1. It toggles an external status LED on GPIO 27 every 500 ms using the
framework's event-driven `Device` and `Led` APIs.

## Build

The recorded validation used Arduino CLI 1.6.1 and the Espressif Arduino core
4.0.0. Install the same versions and the framework library, then compile from
this directory:

```sh
arduino-cli config add board_manager.additional_urls https://espressif.github.io/arduino-esp32/package_esp32_index.json
arduino-cli core update-index
arduino-cli core install esp32:esp32@4.0.0
arduino-cli lib install Modest-IoT-Nano-Framework@2.1.0
arduino-cli compile --fqbn esp32:esp32:esp32doit-devkit-v1 .
```

To reproduce the example's LED wiring, connect an external LED to GPIO 27
through a 220 Ω series resistor to ground. Confirm the board's pinout and
electrical limits before connecting hardware.

`miot` generated and build-validated this source layout; this does not claim
physical-device qualification or replace Arduino CLI for compilation, upload,
or hardware operation.