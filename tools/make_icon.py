"""Generate original multi-resolution Windows icon."""
from pathlib import Path
from PIL import Image, ImageDraw

canvas = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
d = ImageDraw.Draw(canvas)
d.rounded_rectangle((8, 8, 248, 248), radius=42, fill="#172730", outline="#e9bf72", width=8)
# Original stylized rook, inset cutouts and coin.
d.polygon([(42,63),(62,63),(62,85),(80,85),(80,63),(100,63),(100,85),(119,85),(119,63),(139,63),
           (139,107),(125,118),(125,157),(145,177),(145,191),(37,191),(37,177),(57,157),(57,118),(42,107)], fill="#f2e9d5")
d.rounded_rectangle((36,193,147,204),radius=4,fill="#a4bcb1")
d.ellipse((131,110,228,207),fill="#e9bf72",outline="#172730",width=7)
d.ellipse((144,123,215,194),outline="#a16a37",width=3)
d.arc((158,140,201,163),190,360,fill="#172730",width=8)
d.arc((158,156,201,178),0,180,fill="#172730",width=8)
d.line((179,132,179,185),fill="#172730",width=5)
canvas.save(Path(__file__).resolve().parent.parent / "budget-chess.ico",
            sizes=[(16,16),(24,24),(32,32),(48,48),(64,64),(128,128),(256,256)])
