#include "epaper_draw.h"

#if defined(BOARD_SCOTCH_TRANSMITTER)
#include <clib/u8g2.h>
#include <string.h>

namespace epaper {

namespace {
// U8g2 only draws into our buffer here. epaper_panel.cpp talks to the screen.
uint8_t setupOnly(u8x8_t *u8x8, uint8_t msg, uint8_t, void *) {
  static u8x8_display_info_t info = {};
  info.tile_width = info.tile_height = SIZE / 8;
  info.pixel_width = info.pixel_height = SIZE;
  if (msg == U8X8_MSG_DISPLAY_SETUP_MEMORY) u8x8_d_helper_display_setup_memory(u8x8, &info);
  return 1;
}

void right(u8g2_t *g, int x, int y, const char *s) { u8g2_DrawStr(g, x - u8g2_GetStrWidth(g, s), y, s); }
}  // namespace

void draw(const logic::ScreenText &t, uint8_t turns, uint8_t *image) {
  static const u8g2_cb_t *const ROTATION[] = {U8G2_R0, U8G2_R1, U8G2_R2, U8G2_R3};
  u8g2_t g;
  u8g2_SetupDisplay(&g, setupOnly, u8x8_cad_empty, u8x8_byte_empty, u8x8_dummy_cb);
  u8g2_SetupBuffer(&g, image, SIZE / 8, u8g2_ll_hvline_horizontal_right_lsb, ROTATION[turns % 4]);
  u8g2_ClearBuffer(&g);

  // The headline: white on black whenever a receiver may be armed.
  constexpr int BAR = 40;
  if (t.live) u8g2_DrawBox(&g, 0, 0, SIZE, BAR);
  u8g2_SetFontMode(&g, 1);
  u8g2_SetDrawColor(&g, t.live ? 0 : 1);
  u8g2_SetFont(&g, u8g2_font_helvB24_tr);
  if (u8g2_GetStrWidth(&g, t.head) > SIZE - 4) u8g2_SetFont(&g, u8g2_font_helvB18_tr);
  u8g2_DrawStr(&g, (SIZE - u8g2_GetStrWidth(&g, t.head)) / 2, 32, t.head);
  u8g2_SetDrawColor(&g, 1);

  u8g2_SetFont(&g, u8g2_font_9x15B_tr);
  u8g2_DrawStr(&g, 2, 57, t.target);
  u8g2_SetFont(&g, u8g2_font_7x13_tr);
  right(&g, SIZE - 2, 57, t.battery);
  u8g2_SetFont(&g, u8g2_font_8x13B_tr);
  u8g2_DrawStr(&g, 2, 75, t.hint);
  u8g2_DrawHLine(&g, 0, 82, SIZE);

  for (int i = 0; i < t.rowCount; ++i) {
    int y = 97 + i * 16;
    u8g2_SetFont(&g, u8g2_font_9x15B_tr);
    u8g2_DrawStr(&g, 2, y, t.rows[i].main);
    u8g2_SetFont(&g, u8g2_font_7x13_tr);
    right(&g, SIZE - 2, y, t.rows[i].detail);
  }

  for (int i = 0; i < IMAGE_BYTES; ++i) image[i] = ~image[i];  // U8g2 draws in ones
}

}  // namespace epaper
#endif
