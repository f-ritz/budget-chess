import json
import tempfile
import unittest
from pathlib import Path

from appearance import (THEMES, BOARDS, BOARD_FAMILIES, boards_in_family, PIECE_SETS, PRESETS, Preferences, load_preferences, save_preferences)
from artwork import board_image, material_tile, piece_image, create_piece
from piece_styles import ADDITIONAL_SETS
from PIL import Image, ImageStat, ImageChops
import hashlib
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

    def test_board_finish_filters(self):
        self.assertEqual(boards_in_family("All finishes"),tuple(BOARDS))
        self.assertEqual([len(boards_in_family(f)) for f in ("Solid colors","Wood","Marble","Metal")],[5,10,8,8])
        grouped=[b for family in BOARD_FAMILIES if family!="All finishes" for b in boards_in_family(family)]
        self.assertEqual(len(grouped),len(set(grouped)))
        self.assertEqual(set(grouped),set(BOARDS))

    def test_original_board_choices_are_preserved(self):
        for board in ("Meadow","Walnut","Maple","Glacier","Slate","Rosewood","Marble","Nightfall","Sandstone"):
            self.assertEqual(Preferences.from_dict({"board":board}).board,board)

    def test_every_board_has_distinct_readable_squares(self):
        fingerprints=set()
        for style in BOARDS:
            with self.subTest(style=style):
                image=board_image(style,320)
                self.assertEqual(image.size,(320,320))
                light=ImageStat.Stat(image.crop((2,2,38,38)))
                dark=ImageStat.Stat(image.crop((42,2,78,38)))
                diagonal=ImageStat.Stat(image.crop((42,42,78,78)))
                self.assertGreater(sum(light.mean)/3-sum(dark.mean)/3,28)
                self.assertLess(sum(abs(x-y) for x,y in zip(light.mean,diagonal.mean)),48)
                if BOARDS[style].finish=="flat":
                    self.assertEqual(light.stddev,[0,0,0])
                else:
                    self.assertGreater(sum(light.stddev)/3,1.5)
                fingerprints.add(hashlib.sha256(image.tobytes()).hexdigest())
        self.assertEqual(len(fingerprints),len(BOARDS))

    def test_textures_are_deterministic(self):
        for board in ("Walnut","Carrara","Brushed Steel"):
            first=material_tile(board,0,0).tobytes()
            self.assertNotEqual(first,material_tile(board,0,1).tobytes())
            material_tile.cache_clear()
            self.assertEqual(material_tile(board,0,0).tobytes(),first)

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

    def test_piece_sets_include_all_new_and_legacy_styles(self):
        self.assertEqual(len(PIECE_SETS),19)
        self.assertEqual(len(set(PIECE_SETS)),19)
        self.assertEqual(set(PIECE_SETS)-set(ADDITIONAL_SETS),{"Regency","Modern","Medallions","Classic glyphs"})
        for style in PIECE_SETS:
            self.assertEqual(Preferences.from_dict({"pieces":style}).pieces,style)

    def test_styles_visually_distinct_and_sides_readable_at_small_scale(self):
        fingerprints=set()
        for style in PIECE_SETS[:-1]:
            sig=hashlib.sha256()
            with self.subTest(style=style):
                for kind in "KQRBNP":
                    white=piece_image(kind,WHITE,style,40)
                    black=piece_image(kind,BLACK,style,40)
                    # Compare how the sprites look on a mid-tone board, not invisible pixels.
                    w=Image.new("RGBA",(40,40),"#8c968d"); w.alpha_composite(white)
                    b=Image.new("RGBA",(40,40),"#8c968d"); b.alpha_composite(black)
                    delta=ImageStat.Stat(ImageChops.difference(w.convert("RGB"),b.convert("RGB")))
                    self.assertGreater(sum(delta.mean)/3,7)
                    for im in (white,black):
                        box=im.getchannel("A").getbbox()
                        self.assertIsNotNone(box)
                        self.assertGreaterEqual(box[2]-box[0],14)
                        self.assertGreaterEqual(box[3]-box[1],18)
                        sig.update(im.tobytes())
                fingerprints.add(sig.hexdigest())
        self.assertEqual(len(fingerprints),len(PIECE_SETS)-1)

    def test_material_piece_rendering_is_deterministic(self):
        for style in ("Carved Wood","Steel & Brass","Marble & Onyx","Porcelain","Crystal"):
            with self.subTest(style=style):
                self.assertEqual(create_piece("N",WHITE,style).tobytes(),
                                 create_piece("N",WHITE,style).tobytes())


if __name__ == "__main__":
    unittest.main()
