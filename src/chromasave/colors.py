# ChromaSave - OrcaSlicer Post-processing plugin for filament optimization and waste reduction.
# Copyright (C) 2026 Luis Miguel Lara (deathstroke-co)
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU Affero General Public License as published
# by the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU Affero General Public License for more details.
#
# You should have received a copy of the GNU Affero General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Static CSS3/X11 color palette and RGB nearest-neighbor matcher (zero-dependency)."""

CSS3_COLORS: dict[str, tuple[int, int, int]] = {
    # Reds & Pinks
    "Indian Red": (205, 92, 92),
    "Light Coral": (240, 128, 128),
    "Salmon": (250, 128, 114),
    "Dark Salmon": (233, 150, 122),
    "Light Salmon": (255, 160, 122),
    "Crimson": (220, 20, 60),
    "Red": (255, 0, 0),
    "Firebrick": (178, 34, 34),
    "Dark Red": (139, 0, 0),
    "Pink": (255, 192, 203),
    "Light Pink": (255, 182, 193),
    "Hot Pink": (255, 105, 180),
    "Deep Pink": (255, 20, 147),
    "Medium Violet Red": (199, 21, 133),
    "Pale Violet Red": (219, 112, 147),
    # Oranges
    "Coral": (255, 127, 80),
    "Tomato": (255, 99, 71),
    "Orange Red": (255, 69, 0),
    "Dark Orange": (255, 140, 0),
    "Orange": (255, 165, 0),
    # Yellows
    "Gold": (255, 215, 0),
    "Yellow": (255, 255, 0),
    "Light Yellow": (255, 255, 224),
    "Lemon Chiffon": (255, 250, 205),
    "Light Goldenrod Yellow": (250, 250, 210),
    "Papaya Whip": (255, 239, 213),
    "Moccasin": (255, 228, 181),
    "Peach Puff": (255, 218, 185),
    "Pale Goldenrod": (238, 232, 170),
    "Khaki": (240, 230, 140),
    "Dark Khaki": (189, 183, 107),
    # Purples
    "Lavender": (230, 230, 250),
    "Thistle": (216, 191, 216),
    "Plum": (221, 160, 221),
    "Violet": (238, 130, 238),
    "Orchid": (218, 112, 214),
    "Magenta": (255, 0, 255),
    "Medium Orchid": (186, 85, 211),
    "Medium Purple": (147, 112, 219),
    "Rebecca Purple": (102, 51, 153),
    "Blue Violet": (138, 43, 226),
    "Dark Violet": (148, 0, 211),
    "Dark Orchid": (153, 50, 204),
    "Dark Magenta": (139, 0, 139),
    "Purple": (128, 0, 128),
    "Indigo": (75, 0, 130),
    "Slate Blue": (106, 90, 205),
    "Dark Slate Blue": (72, 61, 139),
    "Medium Slate Blue": (123, 104, 238),
    # Greens
    "Green Yellow": (173, 255, 47),
    "Chartreuse": (127, 255, 0),
    "Lawn Green": (124, 252, 0),
    "Lime": (0, 255, 0),
    "Lime Green": (50, 205, 50),
    "Pale Green": (152, 251, 152),
    "Light Green": (144, 238, 144),
    "Medium Spring Green": (0, 250, 154),
    "Spring Green": (0, 255, 127),
    "Medium Sea Green": (60, 179, 113),
    "Sea Green": (46, 139, 87),
    "Forest Green": (34, 139, 34),
    "Green": (0, 128, 0),
    "Dark Green": (0, 100, 0),
    "Yellow Green": (154, 205, 50),
    "Olive Drab": (107, 142, 35),
    "Olive": (128, 128, 0),
    "Dark Olive Green": (85, 107, 47),
    "Medium Aquamarine": (102, 205, 170),
    "Dark Sea Green": (143, 188, 139),
    "Light Sea Green": (32, 178, 170),
    "Dark Cyan": (0, 139, 139),
    "Teal": (0, 128, 128),
    # Blues & Cyans
    "Cyan": (0, 255, 255),
    "Light Cyan": (224, 255, 255),
    "Pale Turquoise": (175, 238, 238),
    "Aquamarine": (127, 255, 212),
    "Turquoise": (64, 224, 208),
    "Medium Turquoise": (72, 209, 204),
    "Dark Turquoise": (0, 206, 209),
    "Cadet Blue": (95, 158, 160),
    "Steel Blue": (70, 130, 180),
    "Light Steel Blue": (176, 196, 222),
    "Powder Blue": (176, 224, 230),
    "Light Blue": (173, 216, 230),
    "Sky Blue": (135, 206, 235),
    "Light Sky Blue": (135, 206, 250),
    "Deep Sky Blue": (0, 191, 255),
    "Dodger Blue": (30, 144, 255),
    "Cornflower Blue": (100, 149, 237),
    "Royal Blue": (65, 105, 225),
    "Blue": (0, 0, 255),
    "Medium Blue": (0, 0, 205),
    "Dark Blue": (0, 0, 139),
    "Navy": (0, 0, 128),
    "Midnight Blue": (25, 25, 112),
    # Browns
    "Cornsilk": (255, 248, 220),
    "Blanched Almond": (255, 235, 205),
    "Bisque": (255, 228, 196),
    "Navajo White": (255, 222, 173),
    "Wheat": (245, 222, 179),
    "Burlywood": (222, 184, 135),
    "Tan": (210, 180, 140),
    "Rosy Brown": (188, 143, 143),
    "Sandy Brown": (244, 164, 96),
    "Goldenrod": (218, 165, 32),
    "Dark Goldenrod": (184, 134, 11),
    "Peru": (205, 133, 63),
    "Chocolate": (210, 105, 30),
    "Saddle Brown": (139, 69, 19),
    "Sienna": (160, 82, 45),
    "Brown": (165, 42, 42),
    "Maroon": (128, 0, 0),
    # Whites
    "White": (255, 255, 255),
    "Snow": (255, 250, 250),
    "Honeydew": (240, 255, 240),
    "Mint Cream": (245, 255, 250),
    "Azure": (240, 255, 255),
    "Alice Blue": (240, 248, 255),
    "Ghost White": (248, 248, 255),
    "White Smoke": (245, 245, 245),
    "Seashell": (255, 245, 238),
    "Beige": (245, 245, 220),
    "Old Lace": (253, 245, 230),
    "Floral White": (255, 250, 240),
    "Ivory": (255, 255, 240),
    "Antique White": (250, 235, 215),
    "Linen": (250, 240, 230),
    "Lavender Blush": (255, 240, 245),
    "Misty Rose": (255, 228, 225),
    # Grays & Black
    "Gainsboro": (220, 220, 220),
    "Light Gray": (211, 211, 211),
    "Silver": (192, 192, 192),
    "Dark Gray": (169, 169, 169),
    "Gray": (128, 128, 128),
    "Dim Gray": (105, 105, 105),
    "Light Slate Gray": (119, 136, 153),
    "Slate Gray": (112, 128, 144),
    "Dark Slate Gray": (47, 79, 79),
    "Black": (0, 0, 0),
}


def hex_to_color_name(hex_code: str) -> str:
    """Converts a HEX color (#RRGGBB or #RGB) to its closest CSS3/X11 color name."""
    cleaned = hex_code.strip()
    if not cleaned.startswith("#"):
        return cleaned

    hex_digits = cleaned[1:]
    if len(hex_digits) == 3:
        hex_digits = "".join(ch * 2 for ch in hex_digits)
    elif len(hex_digits) != 6:
        return cleaned

    try:
        r = int(hex_digits[0:2], 16)
        g = int(hex_digits[2:4], 16)
        b = int(hex_digits[4:6], 16)
    except ValueError:
        return cleaned

    closest_name, _ = min(
        CSS3_COLORS.items(),
        key=lambda item: (
            (r - item[1][0]) ** 2
            + (g - item[1][1]) ** 2
            + (b - item[1][2]) ** 2
        ),
    )
    return closest_name

