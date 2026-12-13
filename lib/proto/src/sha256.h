#pragma once
// Small portable SHA-256 and HMAC-SHA256, so the protocol code is identical on
// the ESP32 and in the native unit tests.
#include <stddef.h>
#include <stdint.h>

namespace proto {

class Sha256 {
 public:
  Sha256();
  void update(const uint8_t *data, size_t len);
  void finish(uint8_t out[32]);

 private:
  void block(const uint8_t *p);
  uint32_t h_[8];
  uint8_t buf_[64];
  size_t bufLen_ = 0;
  uint64_t total_ = 0;
};

void hmacSha256(const uint8_t *key, size_t keyLen, const uint8_t *msg, size_t msgLen, uint8_t out[32]);

}  // namespace proto
