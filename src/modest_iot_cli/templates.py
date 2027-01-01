"""Render the single reviewed Arduino CLI status-indicator project template.

Templates are enabled only for an exact release, integration, board, and
component selection that has a corresponding support-evidence record.
"""

from __future__ import annotations

import json
from typing import Mapping

from .scaffolding import ProjectRequest

_FRAMEWORK_RELEASE = "v2.1.0"
_BUILD_INTEGRATION = "arduino_cli"
_BOARD_ID = "board.esp32-devkit-v1"
_COMPONENT_IDS = ("actuator.status_indicator_led",)


def render_project_files(
    request: ProjectRequest, framework_release: str
) -> Mapping[str, str]:
    """Render files for the exact reviewed status-indicator selection.

    Args:
        request: Validated project request already accepted by compatibility
            policy.
        framework_release: Exact framework release resolved for the request.

    Returns:
        Relative project paths mapped to UTF-8 file contents.

    Raises:
        ValueError: If the request differs from the only bundled, evidence-backed
            template selection.
    """
    if (
        request.framework_edition != "arduino"
        or framework_release != _FRAMEWORK_RELEASE
        or request.build_integration != _BUILD_INTEGRATION
        or request.board_id != _BOARD_ID
        or request.component_ids != _COMPONENT_IDS
        or request.sensor_ids
        or request.connectivity_id is not None
        or request.configurations
        or request.simulator is not None
    ):
        raise ValueError("No template is available for this exact selection.")

    manifest = json.dumps(
        request.manifest(framework_release).to_dict(), indent=2, sort_keys=True
    )
    return {
        f"{request.name}.ino": _status_indicator_sketch(),
        "miot-project.json": f"{manifest}\n",
        "README.md": _project_readme(),
    }


def _status_indicator_sketch() -> str:
    """Return the framework-v2.1.0 status-indicator sketch source.

    Returns:
        An Arduino sketch using the reviewed ``Device`` and ``Led`` APIs.
    """
    return """#include <Arduino.h>
#include <ModestIoT.h>

namespace {
static const int ASYNC_ENGINE_QUEUE_DEPTH = 5;
static const char* STATUS_INDICATOR_FIRMWARE_VERSION = "STI-909 FW 1.0.0";
static const unsigned long SERIAL_BAUD_RATE = 115200;
static const unsigned long MAIN_LOOP_DELAY_IN_MILLISECONDS = 60000;
static const int SYSTEM_DIAGNOSTIC_LED_PIN = 27;
static const unsigned long BLINK_RATE_IN_MILLISECONDS = 500;
static const uint8_t CORE_TIMER_CHANNEL = 0;
}  // namespace

class StatusIndicator final : public Device {
 private:
  const unsigned long blinkIntervalInMilliseconds;
  Led statusLed;

 public:
  static constexpr int TIMER_EVENT_IDENTIFIER = 300;

  StatusIndicator(int ledPin, unsigned long blinkIntervalInMilliseconds,
                  uint8_t timerChannel = 0)
      : Device(blinkIntervalInMilliseconds, timerChannel),
        blinkIntervalInMilliseconds(blinkIntervalInMilliseconds),
        statusLed(ledPin, false, this) {}

  void on(Event event) override {
    if (event.identifier == StatusIndicator::TIMER_EVENT_IDENTIFIER) {
      statusLed.handle(Led::TOGGLE_LED_COMMAND);
    }
  }

  bool start() {
    Device::setFirmwareVersion(STATUS_INDICATOR_FIRMWARE_VERSION);
    if (!appendSensorToScheduler(this, StatusIndicator::TIMER_EVENT_IDENTIFIER,
                                 blinkIntervalInMilliseconds, 0)) {
      return false;
    }
    return initializeAsynchronousEngine(ASYNC_ENGINE_QUEUE_DEPTH);
  }

  ~StatusIndicator() override { stopAsynchronousEngine(); }
};

static StatusIndicator* statusIndicatorApplication = nullptr;

void setup() {
  Serial.begin(SERIAL_BAUD_RATE);
  statusIndicatorApplication = new StatusIndicator(
      SYSTEM_DIAGNOSTIC_LED_PIN, BLINK_RATE_IN_MILLISECONDS,
      CORE_TIMER_CHANNEL);
  if (!statusIndicatorApplication->start()) {
    Serial.println(F("Status indicator startup failed; LED control is inactive."));
    delete statusIndicatorApplication;
    statusIndicatorApplication = nullptr;
  }
}

void loop() {
  vTaskDelay(pdMS_TO_TICKS(MAIN_LOOP_DELAY_IN_MILLISECONDS));
}
"""


def _project_readme() -> str:
    """Return build and wiring instructions for the generated starter.

    Returns:
        Markdown documenting the tested Arduino CLI workflow and its limits.
    """
    return """# Modest IoT Status Indicator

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
"""
