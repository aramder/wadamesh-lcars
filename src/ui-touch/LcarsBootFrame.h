#pragma once
// The LCARS boot frame, painted by the pre-LVGL boot screen (src/main.cpp) the moment
// the panel is up, before the UI exists. The LVGL boot sequence (lcarsSplashBuild in
// UITask.cpp) starts on exactly this frame and draws the seal into it, so the
// hand-over does not move a pixel: keep the geometry here and in lspFrameDrawCb alike.
// Laid out for 320 x 240. The column's numbers are not painted here (the boot screen
// has no Antonio); the sequence blinks them on.

#include <stdint.h>
#include "LcarsPalette.h"

namespace lcars_boot {

// RGB888 to the panel's RGB565, the way lv_color_hex() rounds (truncation).
constexpr uint16_t rgb565(uint32_t c) {
  return (uint16_t)(((c >> 8) & 0xF800) | ((c >> 5) & 0x07E0) | ((c >> 3) & 0x001F));
}

// The colour at one point, in continuous screen coordinates (pixel x covers [x, x+1)).
// 0 = black (the ground).
inline uint32_t frameAt(float x, float y, int W, int H) {
  using namespace lcars;
  auto inCircle = [](float x, float y, float cx, float cy, float r) {
    const float dx = x - cx, dy = y - cy;
    return dx * dx + dy * dy <= r * r;
  };
  const float Hf = (float)H;
  // The column (36 wide): the top elbow, two blocks, the bottom elbow.
  if (x < 36.0f) {
    if (y < 62.0f) {   // top elbow, outer radius 18 at the top-left
      if (x < 18.0f && y < 18.0f && !inCircle(x, y, 18.0f, 18.0f, 18.0f)) return 0;
      return BLUEY;
    }
    if (y >= 65.0f && y < 118.0f) return ORANGE;
    if (y >= 121.0f && y < 151.0f) return TRUE_MAUVE;
    if (y >= 154.0f) {  // bottom elbow, outer radius 18 at the bottom-left
      if (x < 18.0f && y >= Hf - 18.0f && !inCircle(x, y, 18.0f, Hf - 18.0f, 18.0f)) return 0;
      return ALMOND_CREME;
    }
    return 0;
  }
  // The top arm (14 high): the elbow's colour, a lilac bar, a red cap.
  if (y < 14.0f) {
    if (x < 130.0f) return BLUEY;
    if (x >= 133.0f && x < 263.0f) return LILAC;
    if (x >= 266.0f) return RED;
    return 0;
  }
  // The top fillet: a 10 x 10 square under the arm, minus a radius-10 quarter circle.
  if (x < 46.0f && y < 24.0f) return inCircle(x, y, 46.0f, 24.0f, 10.0f) ? 0 : BLUEY;
  // The bottom arm (14 high) to x 205 with a round end, then the pill from x 250.
  const float ay = Hf - 14.0f;
  if (y >= ay) {
    const float cy = ay + 7.0f;
    if (x < 199.0f) return ALMOND_CREME;
    if (x < 206.0f) return inCircle(x, y, 199.0f, cy, 7.0f) ? ALMOND_CREME : 0;
    if (x >= 257.0f) return BLUEY;
    if (x >= 250.0f) return inCircle(x, y, 257.0f, cy, 7.0f) ? BLUEY : 0;
    return 0;
  }
  // The bottom fillet: a 10 x 10 square over the arm, minus a radius-10 quarter circle.
  if (x < 46.0f && y >= ay - 10.0f) return inCircle(x, y, 46.0f, ay - 10.0f, 10.0f) ? 0 : ALMOND_CREME;
  return 0;
}

// One row of the frame into row[0..W), anti-aliased: pixels whose four corners agree
// take that colour; the rest are averaged over 4 x 4 samples against black.
inline void frameRow(int y, uint16_t* row, int W, int H) {
  for (int x = 0; x < W; ++x) {
    const uint32_t c00 = frameAt((float)x + 0.01f, (float)y + 0.01f, W, H);
    const uint32_t c11 = frameAt((float)x + 0.99f, (float)y + 0.99f, W, H);
    const uint32_t c01 = frameAt((float)x + 0.01f, (float)y + 0.99f, W, H);
    const uint32_t c10 = frameAt((float)x + 0.99f, (float)y + 0.01f, W, H);
    if (c00 == c11 && c00 == c01 && c00 == c10) { row[x] = rgb565(c00); continue; }
    uint32_t r = 0, g = 0, b = 0;
    for (int sy = 0; sy < 4; ++sy)
      for (int sx = 0; sx < 4; ++sx) {
        const uint32_t c = frameAt((float)x + 0.125f + 0.25f * sx, (float)y + 0.125f + 0.25f * sy, W, H);
        r += (c >> 16) & 0xFF; g += (c >> 8) & 0xFF; b += c & 0xFF;
      }
    row[x] = rgb565(((r / 16) << 16) | ((g / 16) << 8) | (b / 16));
  }
}

}  // namespace lcars_boot
