#pragma once
// LCARS Classic palette for the WADA_LCARS skin.
//
// Colour values and their role assignments are from the Classic theme of
// TheLCARS.com (https://www.thelcars.com, colours page and
// assets/classic-2703.css, Version 27 Beta, 2026 Nov 10), used with the author's
// permission. Adapted: the values are
// used as-is but land on the panel's RGB565 steps, and the roles are remapped
// onto wadamesh's ThemeTokens. No CSS, HTML or images from that site are used.
//
// LCARS and STAR TREK are trademarks of CBS Studios Inc. This skin is an
// unofficial, non-commercial fan work and is not affiliated with CBS Studios.

#include <stdint.h>

namespace lcars {

constexpr uint32_t AFRICAN_VIOLET = 0xBAA4E5;   // Classic --font-color, headings, links
constexpr uint32_t ALMOND         = 0xD29B7F;   // Classic --left-frame-color
constexpr uint32_t ALMOND_CREME   = 0xFCC19F;
constexpr uint32_t BARLEY         = 0xEDB378;
constexpr uint32_t BLUEY          = 0x8899FF;   // Classic --left-frame-top-color, --corner-color-top
constexpr uint32_t BROWN          = 0x895129;
constexpr uint32_t BUTTERSCOTCH   = 0xEA9C72;
constexpr uint32_t DIRTY_MAUVE    = 0x7A506D;
constexpr uint32_t DUSTY_MAUVE    = 0x9D698A;
constexpr uint32_t LILAC          = 0x8A72A7;
constexpr uint32_t MARS           = 0xFF2200;
constexpr uint32_t ORANGE         = 0xEB943A;   // Classic --banner-color, --data-cascade-color
constexpr uint32_t RED            = 0xCF4F4F;   // Classic --corner-color-bottom
constexpr uint32_t SUBDUED_SIENNA = 0xC47D69;
constexpr uint32_t TRUE_MAUVE     = 0xC082A9;

constexpr uint32_t BLACK          = 0x000000;   // Classic body background

}  // namespace lcars
