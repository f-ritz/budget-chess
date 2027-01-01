import json
import tempfile
import unittest
from pathlib import Path

from appearance import THEMES, BOARDS, PIECE_SETS, PRESETS, Preferences, load_preferences, save_preferences
from artwork import board_image, piece_image
from engine import WHITE, BLACK


class AppearanceTests(unittest.TestCase):
    def test_default_when_missing(self):
        with tempfile.TemporaryDirectory() as temp:
            self.assertEqual(load_preferences(Path(temp)/"missing.json"), Preferences())

    def test_round_trip(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/"sub"/"appearance.json"
            wanted=Preferences("Midnight","Nightfall","Modern")
            save_preferences(wanted,path)
            self.assertEqual(load_preferences(path),wanted)
            self.assertFalse(path.with_suffix(".tmp").exists())

    def test_recover_partial_and_invalid_settings(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/"appearance.json"
            path.write_text(json.dumps({"theme":"Parchment","board":"no-such-style","pieces":["ignored"]}))
            self.assertEqual(load_preferences(path),Preferences("Parchment","Meadow","Regency"))
            path.write_text("invalid JSON")
            self.assertEqual(load_preferences(path),Preferences())
            path.write_text("[]")
            self.assertEqual(load_preferences(path),Preferences())

    def test_all_named_presets_valid(self):
        for name,(theme,board,pieces) in PRESETS.items():
            with self.subTest(name=name):
                self.assertIn(theme,THEMES)
                self.assertIn(board,BOARDS)
                self.assertIn(pieces,PIECE_SETS)

    def test_every_board_has_eight_by_eight_squares(self):
        for style in BOARDS:
            with self.subTest(style=style):
                image=board_image(style,320)
                self.assertEqual(image.size,(320,320))
                self.assertNotEqual(image.getpixel((20,20)),image.getpixel((60,20)))
                # opposite diagonal squares are the same basic color family
                a,b=image.getpixel((20,20)),image.getpixel((60,60))
                self.assertLess(sum(abs(x-y) for x,y in zip(a,b)),52)

    def test_textures_are_deterministic(self):
        first=board_image("Walnut",320).tobytes()
        board_image.cache_clear()
        self.assertEqual(board_image("Walnut",320).tobytes(),first)

    def test_piece_images_are_distinct_and_transparent(self):
        for style in PIECE_SETS[:-1]:
            for color in (WHITE,BLACK):
                with self.subTest(style=style,color=color):
                    icons=[piece_image(kind,color,style,80) for kind in "KQRBNP"]
                    self.assertEqual(len({im.tobytes() for im in icons}),6)
                    for im in icons:
                        self.assertEqual(im.mode,"RGBA")
                        self.assertEqual(im.size,(80,80))
                        self.assertEqual(im.getpixel((0,0))[3],0)
                        self.assertGreater(im.getchannel("A").getextrema()[1],240)


if __name__ == "__main__":
    unittest.main()
