"""Original, scalable chess illustrations and board textures.

All designs are drawn procedurally. No external chess artwork is used.
"""
import math
import random
import zlib
from functools import lru_cache
from PIL import Image, ImageDraw, ImageColor
from appearance import BOARDS
from engine import WHITE
from piece_styles import ADDITIONAL_SETS, render_additional

S = 256


def tint(rgb, shift):
    return tuple(max(0, min(255, round(c + shift))) for c in rgb)


def mix(a, b, strength):
    return tuple(max(0, min(255, round(x+(y-x)*strength))) for x,y in zip(a,b))


# Material-specific grain density, figure, contrast, and pore intensity.
WOOD = {
    "walnut":   (0.55, 9.0, 24.0, 0.12),
    "maple":    (0.95, 3.5, 13.0, 0.08),
    "rosewood": (0.62, 6.0, 26.0, 0.13),
    "oak":      (0.47, 11.0, 25.0, 0.22),
    "cherry":   (0.72, 4.0, 18.0, 0.10),
    "mahogany": (0.40, 6.0, 25.0, 0.14),
    "teak":     (0.54, 5.0, 21.0, 0.16),
    "birch":    (0.84, 3.0, 12.0, 0.08),
    "zebra":    (0.29, 3.5, 39.0, 0.08),
    "burl":     (0.36, 8.5, 29.0, 0.12),
}

# Vein count/scale, width, and contrast per mineral.
MARBLE = {
    "classic":   (0.095, 0.20, 0.56),
    "carrara":   (0.100, 0.17, 0.60),
    "calacatta": (0.063, 0.23, 0.72),
    "nero":      (0.102, 0.16, 0.72),
    "verde":     (0.112, 0.21, 0.70),
    "emperador": (0.155, 0.22, 0.54),
    "rosso":     (0.135, 0.20, 0.65),
    "sodalite":  (0.082, 0.25, 0.70),
}

# Directional brush intensity, reflected light and anisotropy.
METAL = {
    "steel":     (0.17, 32.0, 0.32),
    "titanium":  (0.12, 20.0, 0.26),
    "copper":    (0.16, 34.0, 0.42),
    "brass":     (0.15, 39.0, 0.36),
    "bronze":    (0.19, 24.0, 0.25),
    "gunmetal":  (0.18, 42.0, 0.36),
    "anodized":  (0.14, 30.0, 0.42),
    "champagne": (0.13, 38.0, 0.35),
}

TEX_SIZE = 144


def noise(rng, width, height, size=TEX_SIZE):
    """Seeded, interpolated scalar field with independently controlled grain axes."""
    sample = Image.frombytes("L", (width, height),
                             bytes(rng.randrange(256) for _ in range(width*height)))
    return sample.resize((size,size), Image.Resampling.BICUBIC).tobytes()


@lru_cache(maxsize=180)
def material_tile(style_name, tone, variant):
    """Create one deterministic material sample; resize/reuse it at any board size."""
    style = BOARDS[style_name]
    base = ImageColor.getrgb(style.light if tone == 0 else style.dark)
    n = TEX_SIZE
    rng = random.Random(zlib.crc32(style_name.encode("utf-8")) + 4001*tone + 8779*variant)
    coarse = noise(rng,5,5)
    fine = noise(rng,52,52)
    pixels = []
    phase = rng.uniform(0,math.tau)

    if style.finish == "wood":
        freq, figure, contrast, pores = WOOD[style.profile]
        grain = noise(rng,7,110)
        mid = noise(rng,12,32)
        basin_x, basin_y = rng.uniform(15,130),rng.uniform(15,130)
        for y in range(n):
            for x in range(n):
                i=y*n+x
                shift=(coarse[i]-128)/128
                curve=y + figure*(math.sin(x*.025+phase)+.65*shift) + 2.2*math.sin(x*.063+phase)
                if style.profile == "burl":
                    curve=math.hypot((x-basin_x)*.72,y-basin_y) + 7*math.sin(y*.055+phase) + 8*shift
                phase_at=curve*freq + 1.1*math.sin(curve*.062+phase)
                ring=math.sin(phase_at)
                narrow=max(0,ring)**10
                # Cross-grain mineral variation and narrow pores.
                delta=contrast*(ring*.45-narrow*.5) + (grain[i]-128)*pores + (mid[i]-128)*.08 + (fine[i]-128)*.025 + shift*5
                if style.profile == "zebra":
                    delta+=contrast*.48*math.sin(curve*.15+phase)
                pixels.append(tint(base,delta))
    elif style.finish == "marble":
        freq, width, strength = MARBLE[style.profile]
        cloud=noise(rng,9,8)
        disruption=noise(rng,25,22)
        vein_color=ImageColor.getrgb(style.veins[tone])
        angle=rng.uniform(.62,1.0)
        for y in range(n):
            for x in range(n):
                i=y*n+x
                large=(coarse[i]-128)/128
                small=(cloud[i]-128)/128
                warp=large*1.85 + small*.48 + (disruption[i]-128)*.0035
                main=(x*angle+y*.72)*freq + warp + phase
                distance=abs(math.sin(main))
                primary=max(0,1-distance/width)**1.45
                secondary_distance=abs(math.sin((x*.92-y*.47)*freq*1.63 + warp*.82 + (disruption[i]-128)*.008+phase))
                secondary=max(0,1-secondary_distance/(width*.34))**1.7
                # A broad mineral cloud beneath thin, interleaving polished veins.
                shift=large*13+small*7+(fine[i]-128)*.028+(1-distance)*4.5
                mineral=tint(base,shift)
                amount=min(.89,strength*primary + strength*.46*secondary)
                pixels.append(mix(mineral,vein_color,amount))
    elif style.finish == "metal":
        brush_strength, sheen, slope = METAL[style.profile]
        brush=noise(rng,4,138)
        wider=noise(rng,12,75)
        center=rng.uniform(42,120)
        for y in range(n):
            for x in range(n):
                i=y*n+x
                # A broad specular band, horizontal abrasion, and fine satin grain.
                spec=math.exp(-((x+y*slope-center)/36)**2)
                glint=math.exp(-((x+y*slope-center-31)/10)**2)*.11
                shift=sheen*(spec+glint-.43)+(brush[i]-128)*brush_strength+(wider[i]-128)*.055+(fine[i]-128)*.025
                pixels.append(tint(base,shift))
    else:
        return Image.new("RGB",(n,n),base)

    img=Image.new("RGB",(n,n))
    img.putdata(pixels)
    return img


@lru_cache(maxsize=12)
def board_image(style_name, size):
    """Scale the original material textures onto 64 alternating squares."""
    board = BOARDS[style_name]
    tile=max(1,size//8)
    size=8*tile
    img=Image.new("RGB",(size,size))
    draw=ImageDraw.Draw(img)
    colors=(ImageColor.getrgb(board.light),ImageColor.getrgb(board.dark))
    rng=random.Random(4522)
    if board.finish != "flat":
        # Six source samples are cached independently of board scale.
        variants={(tone,v):material_tile(style_name,tone,v).resize((tile,tile),Image.Resampling.LANCZOS)
                  for tone in (0,1) for v in range(3)}
    for y in range(8):
        for x in range(8):
            left,top=x*tile,y*tile
            tone=(x+y)%2
            if board.finish=="flat":
                draw.rectangle((left,top,left+tile-1,top+tile-1),fill=colors[tone])
                continue
            img.paste(variants[tone,rng.randrange(3)],(left,top))
            if board.finish=="metal" and tile>=12:
                # Fine bevel on individual metal inlays; not a heavy grid line.
                draw.line((left,top,left+tile-1,top),fill=tint(colors[tone],18),width=1)
                draw.line((left,top,left,top+tile-1),fill=tint(colors[tone],11),width=1)
                draw.line((left,top+tile-1,left+tile-1,top+tile-1),fill=tint(colors[tone],-13),width=1)
                draw.line((left+tile-1,top,left+tile-1,top+tile-1),fill=tint(colors[tone],-10),width=1)
    return img


def polygon(draw, xy, fill, outline, width=5):
    draw.polygon(xy, fill=fill)
    if outline:
        draw.line([*xy,xy[0]], fill=outline, width=width, joint="curve")


def create_piece(kind, color, style):
    """Render a single chess piece at source resolution with an alpha channel."""
    if style in ADDITIONAL_SETS:
        return render_additional(kind,color,style,material_tile)
    img = Image.new("RGBA", (S, S), (0,0,0,0))
    d = ImageDraw.Draw(img)
    white = color == WHITE
    main = "#f5efe0" if white else "#353c40"
    outline = "#343a3b" if white else "#13191d"
    detail = "#7e7566" if white else "#a8b5b5"
    shade = "#ddd2b9" if white else "#1d2529"
    bright = "#ffffff" if white else "#6a797d"

    if style == "Medallions":
        d.ellipse((20,20,236,236), fill="#182025", outline="#182025", width=3)
        d.ellipse((18,13,238,233), fill="#e9ce96" if white else "#304447", outline="#2c3435", width=6)
        d.ellipse((30,25,226,221), outline="#9f8052" if white else "#91aaa6", width=4)
        symbol = create_piece(kind, WHITE, "Modern")
        symbol = symbol.resize((166,166), Image.Resampling.LANCZOS)
        img.alpha_composite(symbol, (45,34))
        return img

    if style == "Modern":
        # Bold, simplified geometric forms with visibly different silhouettes.
        base = [(53,187),(203,187),(216,219),(40,219)]
        polygon(d, base, main, outline, 6)
        if kind == "P":
            d.ellipse((88,37,168,117), fill=main, outline=outline, width=6)
            polygon(d, [(104,110),(152,110),(177,181),(79,181)], main, outline, 6)
        elif kind == "R":
            polygon(d, [(66,51),(95,51),(95,75),(113,75),(113,51),(143,51),(143,75),(161,75),(161,51),(190,51),
                        (190,106),(161,123),(171,181),(85,181),(95,123),(66,106)], main,outline,6)
        elif kind == "N":
            polygon(d, [(74,181),(94,138),(58,151),(50,111),(111,41),(142,25),(145,56),(174,78),(206,181)],main,outline,6)
            d.ellipse((111,76,128,93), fill=outline)
            d.line([(79,119),(100,112)],fill=outline,width=6)
        elif kind == "B":
            polygon(d, [(70,181),(105,128),(87,103),(91,75),(128,28),(167,76),(169,104),(151,129),(186,181)],main,outline,6)
            d.line([(142,45),(115,92)], fill=outline,width=7)
        elif kind == "Q":
            polygon(d, [(60,83),(91,118),(105,72),(128,114),(151,72),(165,118),(196,83),(174,181),(82,181)],main,outline,6)
            for cx,cy in ((60,65),(105,54),(151,54),(196,65)):
                d.ellipse((cx-13,cy-13,cx+13,cy+13),fill=main,outline=outline,width=5)
        else: # king
            polygon(d, [(112,25),(144,25),(144,48),(168,48),(168,78),(144,78),(144,104),(173,91),(194,119),
                        (169,181),(87,181),(62,119),(83,91),(112,104),(112,78),(88,78),(88,48),(112,48)],main,outline,6)
        return img

    # Regency: conventional chess silhouettes with original contours and detail.
    # The shared sculpted foot is deliberately distinct from any proprietary set.
    d.ellipse((34,203,222,232), fill=(0,0,0,35))
    if kind == "P":
        d.ellipse((90,39,166,115),fill=main,outline=outline,width=5)
        d.ellipse((101,48,125,63),fill=bright)
        polygon(d, [(109,109),(147,109),(151,145),(171,181),(85,181),(105,145)],main,outline)
        d.rounded_rectangle((90,107,166,124),radius=8,fill=shade,outline=outline,width=4)
    elif kind == "R":
        polygon(d,[(62,42),(88,42),(88,67),(108,67),(108,42),(148,42),(148,67),(168,67),(168,42),(194,42),
                   (194,99),(174,118),(165,164),(180,181),(76,181),(91,164),(82,118),(62,99)],main,outline)
        d.rounded_rectangle((76,95,180,116),radius=5,fill=shade,outline=outline,width=4)
        d.line([(103,120),(111,160)],fill=bright,width=5)
    elif kind == "N":
        polygon(d,[(68,181),(74,155),(111,110),(79,125),(61,144),(43,133),(48,104),(84,60),(103,43),
                   (142,30),(144,49),(163,58),(188,83),(201,140),(194,181)],main,outline)
        polygon(d,[(144,55),(169,70),(185,101),(192,143),(183,173),(167,177),(169,131),(153,91)],shade,detail,3)
        d.ellipse((96,73,113,89),fill=outline)
        d.line([(55,118),(70,115),(81,104)],fill=detail,width=5,joint="curve")
        d.line([(100,58),(134,51)], fill=bright, width=5)
    elif kind == "B":
        polygon(d,[(102,113),(154,113),(152,144),(173,181),(83,181),(104,144)],main,outline)
        d.ellipse((95,102,161,125),fill=shade,outline=outline,width=4)
        polygon(d,[(128,26),(147,43),(165,65),(173,83),(166,103),(151,112),(105,112),(90,103),(83,83),(91,65),(109,43)],main,outline)
        d.line([(149,47),(120,83)],fill=outline,width=7)
        d.ellipse((119,18,137,36),fill=main,outline=outline,width=4)
        d.line([(108,49),(96,72)],fill=bright,width=5)
    elif kind == "Q":
        polygon(d,[(58,76),(87,115),(100,70),(128,113),(156,70),(169,115),(198,76),(179,137),(165,179),(91,179),(77,137)],main,outline)
        for cx,cy in ((58,65),(100,55),(156,55),(198,65)):
            d.ellipse((cx-13,cy-13,cx+13,cy+13),fill=main,outline=outline,width=4)
        d.ellipse((115,40,141,66),fill=main,outline=outline,width=4)
        d.rounded_rectangle((81,128,175,147),radius=7,fill=shade,outline=outline,width=4)
        d.line([(108,148),(104,174)],fill=bright,width=5)
    else: # king
        polygon(d,[(116,19),(140,19),(140,44),(166,44),(166,68),(140,68),(140,94),(116,94),(116,68),(90,68),(90,44),(116,44)],main,outline)
        polygon(d,[(78,85),(107,99),(128,121),(149,99),(178,85),(198,102),(195,125),(172,155),(166,180),
                   (90,180),(84,155),(61,125),(58,102)],main,outline)
        d.rounded_rectangle((88,139,168,158),radius=7,fill=shade,outline=outline,width=4)
        d.line([(102,101),(116,118)],fill=bright,width=5)
    d.rounded_rectangle((70,174,186,194),radius=8,fill=shade,outline=outline,width=5)
    d.rounded_rectangle((52,191,204,214),radius=8,fill=main,outline=outline,width=5)
    d.rounded_rectangle((40,208,216,226),radius=7,fill=shade,outline=outline,width=5)
    d.line((62,197,194,197),fill=bright,width=3)
    return img


@lru_cache(maxsize=240)
def source_piece(kind, color, style):
    return create_piece(kind, color, style)


@lru_cache(maxsize=256)
def piece_image(kind, color, style, size):
    return source_piece(kind, color, style).resize((size,size), Image.Resampling.NEAREST if style == "Retro Pixel" else Image.Resampling.LANCZOS)
