#pragma once
// Draws a logic::ScreenText as a 200 x 200 image, using only U8g2's C code, so
// tools/screen_preview can make the same pictures on a computer.
#include <stdint.h>

#include "remote_panel.h"

namespace epaper {

constexpr int SIZE = 200;
constexpr int IMAGE_BYTES = SIZE * SIZE / 8;

// Rows from the top, 8 pixels a byte, leftmost in the top bit, 1 = white: the
// order and sense of the SSD1681's memory. `turns`: quarter turns clockwise.
void draw(const logic::ScreenText &text, uint8_t turns, uint8_t *image);

}  // namespace epaper
