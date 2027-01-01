#include <Arduino.h>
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