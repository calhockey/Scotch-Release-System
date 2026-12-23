#pragma once
// The GDEM0154D67WT e-paper panel (SSD1681 controller). A refresh runs by itself
// once started: call poll() until it stops saying Busy.
#include <SPI.h>
#include <stdint.h>

namespace epaper {

class Panel {
 public:
  enum class Status : uint8_t { Idle, Busy, Failed };

  explicit Panel(SPIClass &spi) : spi_(spi) {}
  // Wakes the panel, sends both images (about 50 ms) and starts the refresh. A
  // partial one only moves the pixels that differ from `before`. False: no answer.
  bool start(const uint8_t *before, const uint8_t *image, bool full);
  // Puts the panel to sleep when the refresh has finished. Failed is reported once.
  Status poll();
  uint32_t lastRefreshMs() const { return lastRefreshMs_; }

 private:
  void command(uint8_t c, const uint8_t *data = nullptr, size_t n = 0);
  void window();
  bool waitReady(uint32_t timeoutMs);
  void sleep();

  SPIClass &spi_;
  bool busy_ = false;
  bool full_ = false;
  uint32_t startedMs_ = 0;
  uint32_t lastRefreshMs_ = 0;
};

}  // namespace epaper
