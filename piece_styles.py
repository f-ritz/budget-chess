"""Original additional chess artwork.

All silhouettes, icons and material treatments are generated locally with Pillow.
No font or third-party chess artwork is required by these sets.
"""
from functools import lru_cache
import math
from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageChops, ImageStat

from engine import WHITE

SIZE = 256
ADDITIONAL_SETS = (
    "Staunton", "Tournament", "Art Deco", "Linework", "Heraldic",
    "Carved Wood", "Steel & Brass", "Marble & Onyx", "Porcelain", "Crystal",
    "Gothic", "Relief", "Notation Tiles", "Retro Pixel", "Neon",
)


def bezier(start, segments):
    """Sample cubic curves; clean contours from authored control points."""
    pts = [start]
    x0,y0 = start
    for (x1,y1),(x2,y2),(x3,y3) in segments:
        for i in range(1,15):
            t=i/14
            u=1-t
            pts.append((round(u**3*x0+3*u*u*t*x1+3*u*t*t*x2+t**3*x3),
                        round(u**3*y0+3*u*u*t*y1+3*u*t*t*y2+t**3*y3)))
        x0,y0=x3,y3
    return pts


def curved(draw, start, segments, fill=255):
    draw.polygon(bezier(start,segments),fill=fill)


def rounded_body(d, top=102):
    # Turned stem: curved shoulder, taper, then a broad, flared plinth.
    curved(d,(91,top),[
        ((100,top+14),(111,top+28),(105,top+49)),
        ((101,top+63),(83,179),(70,188)),
        ((86,200),(170,200),(186,188)),
        ((173,179),(155,top+63),(151,top+49)),
        ((145,top+28),(156,top+14),(165,top)),
        ((148,top-6),(108,top-6),(91,top)),
    ])


@lru_cache(maxsize=24)
def sculpture_mask(kind, family="rounded"):
    """Create a distinct silhouette with traditional piece-identifying features."""
    image=Image.new("L",(SIZE,SIZE),0)
    d=ImageDraw.Draw(image)
    if family=="deco":
        # Stepped plinth and angular, architectural forms.
        d.rectangle((40,204,216,226),fill=255)
        d.polygon([(56,183),(200,183),(208,204),(48,204)],fill=255)
        if kind=="P":
            d.polygon([(90,101),(128,62),(166,101),(166,127),(145,137),(163,183),(93,183),(111,137),(90,127)],fill=255)
        elif kind=="R":
            d.polygon([(59,49),(90,49),(90,70),(112,70),(112,49),(144,49),(144,70),(166,70),(166,49),(197,49),
                       (197,104),(174,119),(166,183),(90,183),(82,119),(59,104)],fill=255)
        elif kind=="N":
            d.polygon([(67,182),(78,147),(114,109),(71,125),(44,109),(65,70),(107,38),(139,26),
                       (143,52),(178,66),(201,106),(205,183)],fill=255)
        elif kind=="B":
            d.polygon([(128,25),(176,82),(163,111),(145,127),(166,183),(90,183),(111,127),(93,111),(80,82)],fill=255)
        elif kind=="Q":
            d.polygon([(53,59),(91,101),(101,46),(128,90),(155,46),(165,101),(203,59),(191,120),(164,144),
                       (172,183),(84,183),(92,144),(65,120)],fill=255)
            for x,y in ((53,59),(101,46),(155,46),(203,59)):
                d.ellipse((x-10,y-10,x+10,y+10),fill=255)
        else:
            d.polygon([(116,18),(140,18),(140,42),(166,42),(166,66),(140,66),(140,96),(169,74),(199,108),
                       (176,146),(168,183),(88,183),(80,146),(57,108),(87,74),(116,96),(116,66),(90,66),(90,42),(116,42)],fill=255)
        return image

    if family=="gothic":
        # Tall, narrow Gothic architecture with a tiered octagonal foot.
        d.polygon([(50,216),(63,199),(81,199),(87,186),(169,186),(175,199),(193,199),(206,216),(206,231),(50,231)],fill=255)
        if kind=="P":
            d.polygon([(128,61),(157,94),(147,123),(142,166),(164,186),(92,186),(114,166),(109,123),(99,94)],fill=255)
            d.ellipse((119,51,137,69),fill=255)
        elif kind=="R":
            d.polygon([(75,40),(99,40),(99,62),(117,62),(117,40),(139,40),(139,62),(157,62),(157,40),(181,40),
                       (181,97),(159,115),(152,166),(170,186),(86,186),(104,166),(97,115),(75,97)],fill=255)
        elif kind=="N":
            d.polygon([(79,186),(87,149),(117,111),(67,138),(48,116),(60,94),(103,49),(115,22),(135,49),
                       (152,34),(158,62),(179,85),(193,119),(174,166),(184,186)],fill=255)
        elif kind=="B":
            d.polygon([(128,18),(164,63),(172,83),(152,112),(143,157),(168,186),(88,186),(113,157),(104,112),(84,83),(92,63)],fill=255)
        elif kind=="Q":
            d.polygon([(60,59),(94,96),(105,40),(128,86),(151,40),(162,96),(196,59),(176,113),
                       (151,133),(145,163),(169,186),(87,186),(111,163),(105,133),(80,113)],fill=255)
            for x,y in ((60,56),(105,38),(151,38),(196,56),(128,30)):
                d.polygon([(x,y-10),(x+9,y),(x,y+10),(x-9,y)],fill=255)
            d.rectangle((125,35,131,90),fill=255)
        elif kind=="K":
            d.polygon([(128,11),(141,27),(136,40),(158,40),(172,52),(158,64),(140,64),(140,96),
                       (169,72),(190,109),(164,143),(151,163),(170,186),(86,186),(105,163),(92,143),
                       (66,109),(87,72),(116,96),(116,64),(98,64),(84,52),(98,40),(120,40),(115,27)],fill=255)
        return image

    # Rounded, turned-piece silhouettes. Pawn is conspicuously shorter.
    if kind=="P":
        d.ellipse((93,67,163,137),fill=255)
        d.rounded_rectangle((82,125,174,146),radius=10,fill=255)
        curved(d,(109,139),[
            ((109,157),(97,176),(78,188)),
            ((98,199),(158,199),(178,188)),
            ((159,176),(147,157),(147,139)),
            ((139,136),(117,136),(109,139)),
        ])
    elif kind=="R":
        d.rounded_rectangle((61,55,195,96),radius=5,fill=255)
        for x in (61,112,163):
            d.rectangle((x,42,x+32,69),fill=255)
        d.rounded_rectangle((70,87,186,111),radius=10,fill=255)
        curved(d,(92,105),[
            ((99,132),(94,170),(75,187)),
            ((95,199),(161,199),(181,187)),
            ((162,170),(157,132),(164,105)),
            ((147,101),(109,101),(92,105)),
        ])
    elif kind=="N":
        curved(d,(65,188),[
            ((69,167),(81,143),(111,109)),
            ((93,117),(75,127),(59,137)),
            ((45,137),(38,114),(49,95)),
            ((58,83),(78,66),(95,55)),
            ((105,45),(117,33),(143,24)),
            ((143,38),(145,47),(149,54)),
            ((176,61),(196,89),(201,119)),
            ((209,151),(191,174),(190,188)),
            ((158,202),(91,201),(65,188)),
        ])
    elif kind=="B":
        rounded_body(d,111)
        d.rounded_rectangle((89,103,167,127),radius=10,fill=255)
        curved(d,(128,26),[
            ((139,43),(164,58),(172,78)),
            ((182,104),(160,117),(128,119)),
            ((96,117),(74,104),(84,78)),
            ((92,58),(117,43),(128,26)),
        ])
        d.ellipse((118,17,138,37),fill=255)
    elif kind=="Q":
        rounded_body(d,116)
        d.polygon([(59,74),(88,105),(102,57),(128,105),(154,57),(168,105),(197,74),(175,127),(81,127)],fill=255)
        for x,y in ((59,69),(102,52),(154,52),(197,69),(128,42)):
            d.ellipse((x-12,y-12,x+12,y+12),fill=255)
        d.rectangle((123,45,133,103),fill=255)
        d.rounded_rectangle((79,116,177,137),radius=8,fill=255)
    elif kind=="K":
        rounded_body(d,111)
        d.rounded_rectangle((115,16,141,85),radius=6,fill=255)
        d.rounded_rectangle((90,42,166,66),radius=5,fill=255)
        curved(d,(128,95),[
            ((111,79),(91,75),(75,81)),
            ((53,92),(58,120),(82,138)),
            ((100,147),(156,147),(174,138)),
            ((198,120),(203,92),(181,81)),
            ((165,75),(145,79),(128,95)),
        ])
        d.rounded_rectangle((83,125,173,143),radius=8,fill=255)
    else:
        raise ValueError("Unknown chess piece")

    # A turned foot with visible bands; all six pieces retain this shared visual language.
    d.rounded_rectangle((66,180,190,202),radius=11,fill=255)
    d.ellipse((54,190,202,216),fill=255)
    d.rounded_rectangle((47,201,209,220),radius=9,fill=255)
    d.rounded_rectangle((38,214,218,232),radius=8,fill=255)
    return image


@lru_cache(maxsize=24)
def rounded_light(kind, family):
    """Approximate a lit rounded cross section; cached separately from materials."""
    mask=sculpture_mask(kind,family)
    raw=mask.tobytes()
    out=bytearray(SIZE*SIZE)
    for y in range(SIZE):
        row=raw[y*SIZE:(y+1)*SIZE]
        positions=[x for x,a in enumerate(row) if a]
        if not positions:
            continue
        left,right=positions[0],positions[-1]
        span=max(1,right-left)
        for x in range(left,right+1):
            # Left-of-center key light, dark side, and a slim reflected light on right.
            u=(x-left)/span
            key=math.exp(-((u-.35)/.33)**2)
            spec=math.exp(-((u-.25)/.095)**2)
            rim=math.exp(-((u-.93)/.085)**2)
            band=10*math.cos((y-193)*.27) if y>=180 else 0
            value=61+106*key+46*spec+23*rim+band-9*(y/SIZE)
            out[y*SIZE+x]=max(0,min(255,round(value)))
    return Image.frombytes("L",(SIZE,SIZE),bytes(out))


# Each material has deliberately different light and dark colors and distinct edge treatment.
PALETTES = {
    "Staunton": (
        ("#ad8d62","#ede1c7","#fffdf2","#4d4336","#897553","#f9edcf"),
        ("#10181c","#394447","#899a9a","#11191d","#8b9c9b","#697a7a")),
    "Carved Wood": (
        ("#a47c42","#dcc08a","#fff0bf","#54472f","#8d6d42","#f9e1a0"),
        ("#34241e","#76513d","#ba926a","#201916","#c89461","#977054")),
    "Steel & Brass": (
        ("#596a78","#c1cdd6","#ffffff","#33414d","#6f8393","#eaf7ff"),
        ("#3a2c21","#8c6c39","#e9c17b","#271b14","#e4b86b","#c99b50")),
    "Marble & Onyx": (
        ("#9c9b94","#e9e4d9","#fffefb","#484640","#aaa296","#ffffff"),
        ("#15191d","#374047","#829194","#11161b","#a3b2b0","#7c898f")),
    "Porcelain": (
        ("#aeb8c2","#f4f5e9","#ffffff","#526177","#355986","#eaf4ff"),
        ("#182c53","#34558c","#7fa6d0","#11223f","#b8cfed","#86a8d7")),
}


def outline_image(mask, color, border, halo=True):
    """Small double silhouette edge makes dark pieces readable on dark squares."""
    img=Image.new("RGBA",(SIZE,SIZE),(0,0,0,0))
    if halo and color!=WHITE:
        img.paste("#d4d7d0",(0,0,SIZE,SIZE),mask.filter(ImageFilter.MaxFilter(11)))
    img.paste(border,(0,0,SIZE,SIZE),mask.filter(ImageFilter.MaxFilter(7)))
    return img


def material_shading(kind,family,style,color,texture_provider):
    shadow,base,highlight,border,detail,bright=PALETTES[style][0 if color==WHITE else 1]
    luminance=rounded_light(kind,family)
    if style in ("Carved Wood","Steel & Brass","Marble & Onyx"):
        tone=0 if color==WHITE else 1
        board={"Carved Wood":"Walnut","Steel & Brass":"Bronze","Marble & Onyx":"Nero & Bianco"}[style]
        surface=texture_provider(board,tone,0).resize((SIZE,SIZE),Image.Resampling.LANCZOS)
        gray=ImageOps.grayscale(surface)
        center=ImageStat.Stat(gray).mean[0]
        amplitude={"Carved Wood":2.5,"Steel & Brass":1.4,"Marble & Onyx":3.4}[style]
        variation=gray.point([max(0,min(255,round(128+(i-center)*amplitude))) for i in range(256)])
        luminance=ImageChops.add(luminance,variation,scale=1,offset=-128)
    return ImageOps.colorize(luminance,shadow,highlight,mid=base,midpoint=145),border,detail,bright


def contours(img,kind,family,detail,bright,style=None):
    """Piece-specific carved/printed lines. Unlike the mask, these are decorative."""
    d=ImageDraw.Draw(img)
    if family=="gothic":
        for y in (203,218):
            d.line((65,y,191,y),fill=detail,width=4)
        d.line((128,145,128,180),fill=bright,width=4)
        d.line((113,166,128,148,143,166,128,184,113,166),fill=detail,width=4)
        if kind=="N":
            d.ellipse((101,78,117,91),fill=detail)
            d.line((54,115,79,109),fill=detail,width=5)
            d.line((147,67,174,100,181,139),fill=bright,width=4,joint="curve")
        elif kind=="B":
            d.line((151,49,111,94),fill=detail,width=7)
        elif kind=="R":
            d.line((79,103,177,103),fill=detail,width=5)
            d.line((117,121,117,143,139,143,139,121),fill=bright,width=4)
        else:
            d.line((92,129,164,129),fill=detail,width=5)
        return
    if family=="deco":
        for y in (191,211):
            d.line((64,y,192,y),fill=detail,width=5)
        d.line((128,145,128,179),fill=bright,width=5)
        d.line((109,161,128,146,147,161,128,176,109,161),fill=detail,width=4)
        if kind=="N":
            d.polygon([(105,71),(122,68),(119,84),(106,83)],fill=detail)
            d.line((52,109,75,104,91,93),fill=detail,width=6)
        elif kind=="R":
            d.line((74,99,182,99),fill=detail,width=6)
            d.line((105,120,151,120),fill=bright,width=5)
        elif kind=="B":
            d.line((152,52,107,98),fill=detail,width=7)
        elif kind=="Q":
            d.line((77,119,179,119),fill=detail,width=6)
        elif kind=="K":
            d.line((85,131,171,131),fill=detail,width=6)
        elif kind=="P":
            d.line((107,124,149,124),fill=detail,width=5)
        return
    # Narrow hand-cut contours at the collars and foot.
    d.arc((56,183,200,210),5,175,fill=detail,width=4)
    d.arc((49,198,207,222),5,175,fill=detail,width=4)
    d.line((60,217,196,217),fill=bright,width=3)
    if kind=="P":
        d.arc((84,120,172,145),5,175,fill=detail,width=4)
    elif kind=="R":
        d.line((71,88,185,88),fill=detail,width=5)
        d.arc((74,97,182,120),5,175,fill=detail,width=4)
    elif kind=="B":
        d.line((148,47,112,90),fill=detail,width=8)
        d.arc((91,103,165,129),5,175,fill=detail,width=4)
    elif kind=="N":
        d.ellipse((99,72,116,87),fill=detail)
        d.ellipse((104,73,109,78),fill=bright)
        d.line((49,114,64,112,79,103),fill=detail,width=6,joint="curve")
        d.arc((114,52,187,165),280,76,fill=detail,width=5)
    elif kind=="Q":
        d.arc((80,111,176,137),5,175,fill=detail,width=5)
        d.line((89,132,167,132),fill=bright,width=3)
    elif kind=="K":
        d.arc((84,124,172,146),5,175,fill=detail,width=5)
        d.line((128,87,128,120),fill=detail,width=4)
    if style=="Porcelain":
        # Glazed cobalt/white decoration around the collars and foot.
        d.line((60,211,196,211),fill=detail,width=5)
        for x in (91,109,128,147,165):
            d.ellipse((x-3,207,x+3,213),fill=bright)


def clipped_details(img,mask,kind,family,detail,bright,style=None):
    overlay=Image.new("RGBA",(SIZE,SIZE),(0,0,0,0))
    contours(overlay,kind,family,detail,bright,style)
    overlay.putalpha(ImageChops.multiply(overlay.getchannel("A"),mask))
    img.alpha_composite(overlay)


def render_sculpture(kind,color,style,texture_provider):
    white=color==WHITE
    family="gothic" if style=="Gothic" else "deco" if style in ("Art Deco","Crystal") else "rounded"
    mask=sculpture_mask(kind,family)
    if style in PALETTES:
        fill,border,detail,bright=material_shading(kind,family,style,color,texture_provider)
    elif style=="Tournament":
        border="#23292b"; detail="#414749" if white else "#acb6b9"
        bright="#d3d9d5" if white else "#7c898b"
        fill=Image.new("RGB",(SIZE,SIZE),"#f6f4e9" if white else "#293235")
    elif style=="Linework":
        border="#303b49" if white else "#162737"
        detail="#344558" if white else "#d2e4e7"
        bright="#8ca2b1" if white else "#74aab7"
        fill=Image.new("RGB",(SIZE,SIZE),"#f3f7f5" if white else "#3f5d6e")
    elif style=="Art Deco":
        border="#493c28" if white else "#171e27"
        detail="#a37c40" if white else "#d6b06b"
        bright="#fff3c8" if white else "#e0c085"
        fill=ImageOps.colorize(rounded_light(kind,family),
                               "#a38450" if white else "#202a37",
                               "#fff7dc" if white else "#68798b",
                               mid="#e6d5b3" if white else "#354458")
    elif style=="Gothic":
        border="#4f433b" if white else "#25131c"
        detail="#866b3d" if white else "#d4b36e"
        bright="#fff4d8" if white else "#e0c283"
        fill=ImageOps.colorize(rounded_light(kind,family),
                               "#b9aa8c" if white else "#291729",
                               "#fff9e6" if white else "#96667e",
                               mid="#e4dcc3" if white else "#633c57")
    elif style=="Crystal":
        border="#507e90" if white else "#142d4e"
        detail="#478598" if white else "#c3e8ff"
        bright="#ffffff" if white else "#8ecdf8"
        fill=ImageOps.colorize(rounded_light(kind,family),
                               "#97c7ce" if white else "#133356",
                               "#f5fdff" if white else "#75b4e1",
                               mid="#d7f2f0" if white else "#32608e")
        facet=Image.new("RGBA",(SIZE,SIZE),(0,0,0,0))
        fd=ImageDraw.Draw(facet)
        fd.polygon([(128,0),(53,110),(128,141),(78,235),(0,255),(0,0)],fill=(255,255,255,70))
        fd.polygon([(128,0),(233,85),(128,141),(213,255),(255,255),(255,0)],fill=(7,39,87,67))
        fd.polygon([(53,110),(128,141),(213,255),(0,255)],fill=(79,165,190,43))
        fd.line((128,0,53,110,128,141,213,255),fill=(235,255,255,145),width=4)
        fill=Image.alpha_composite(fill.convert("RGBA"),facet).convert("RGB")
    elif style=="Neon":
        border="#29bed1" if white else "#e780c7"
        detail="#16869b" if white else "#ff9be3"
        bright="#e5ffff" if white else "#ffe4fa"
        fill=ImageOps.colorize(rounded_light(kind,family),
                               "#a4dce1" if white else "#14182e",
                               "#efffff" if white else "#44516d",
                               mid="#d4fbff" if white else "#242944")
    else:
        raise ValueError("Unknown sculpture style: "+style)
    img=outline_image(mask,color,border)
    img.paste(fill,(0,0),mask)

    if style=="Linework":
        # Secondary inner contour, a deliberately more technical look.
        edge=ImageChops.subtract(mask,mask.filter(ImageFilter.MinFilter(9)))
        img.paste(detail,(0,0,SIZE,SIZE),edge)
    if style=="Neon":
        inner=ImageChops.subtract(mask,mask.filter(ImageFilter.MinFilter(7)))
        img.paste(bright,(0,0,SIZE,SIZE),inner)
    clipped_details(img,mask,kind,family,detail,bright,style)
    return img


def heraldic(kind,color,texture_provider):
    white=color==WHITE
    image=Image.new("RGBA",(SIZE,SIZE),(0,0,0,0))
    d=ImageDraw.Draw(image)
    # A heraldic shield, not a circular medallion. Dark and light sides are clearly distinct.
    outer=[(39,32),(128,19),(217,32),(220,122),(203,164),(172,200),(128,239),(84,200),(53,164),(36,122)]
    inner=[(52,45),(128,34),(204,45),(207,120),(191,158),(163,191),(128,224),(93,191),(65,158),(49,120)]
    d.polygon(outer,fill="#302a28" if white else "#c7d2cf")
    d.polygon(inner,fill="#eadab4" if white else "#263d52")
    d.line(inner+[inner[0]],fill="#aa8548" if white else "#a5b9c4",width=5,joint="curve")
    # Use the opposite tonal symbol inside the plaque to maximize contrast.
    symbol=render_sculpture(kind, "Black" if white else WHITE, "Tournament", texture_provider)
    symbol=symbol.resize((169,169),Image.Resampling.LANCZOS)
    image.alpha_composite(symbol,(43,35))
    return image


def pixel_art(kind,color):
    """Low-resolution pixel sprites with deliberately drawn silhouettes."""
    n=24
    mask=Image.new("L",(n,n),0)
    d=ImageDraw.Draw(mask)
    d.rectangle((4,20,19,21),fill=255)
    d.rectangle((5,18,18,19),fill=255)
    if kind=="P":
        d.ellipse((9,7,14,12),fill=255)
        d.rectangle((8,12,15,13),fill=255)
        d.polygon([(10,13),(13,13),(16,17),(7,17)],fill=255)
    elif kind=="R":
        d.rectangle((6,5,17,10),fill=255)
        for x in (6,11,16):
            d.rectangle((x,3,x+2,5),fill=255)
        d.polygon([(8,10),(15,10),(16,17),(7,17)],fill=255)
    elif kind=="N":
        d.polygon([(6,17),(8,13),(11,9),(6,11),(4,10),(5,7),(10,3),(13,2),(13,5),(17,6),(19,10),(18,17)],fill=255)
    elif kind=="B":
        d.polygon([(12,2),(16,7),(16,10),(14,12),(15,15),(17,17),(6,17),(9,15),(10,12),(7,10),(7,7)],fill=255)
    elif kind=="Q":
        d.polygon([(5,5),(8,9),(10,5),(12,8),(14,5),(16,9),(19,5),(17,12),(14,14),(16,17),(7,17),(9,14),(6,12)],fill=255)
        for x,y in ((5,4),(10,3),(14,3),(19,4),(12,2)):
            d.rectangle((x,y,x+1,y+1),fill=255)
    elif kind=="K":
        d.rectangle((11,1,13,9),fill=255)
        d.rectangle((8,4,16,6),fill=255)
        d.polygon([(6,9),(9,8),(12,10),(15,8),(18,9),(17,13),(15,15),(16,17),(7,17),(9,15),(7,13)],fill=255)

    white=color==WHITE
    image=Image.new("RGBA",(n,n),(0,0,0,0))
    image.paste("#293039" if white else "#dbe2dd",(0,0,n,n),mask.filter(ImageFilter.MaxFilter(3)))
    image.paste("#faf2dd" if white else "#26343c",(0,0,n,n),mask)
    d=ImageDraw.Draw(image)
    line="#887e69" if white else "#91a9aa"
    d.line((6,20,17,20),fill=line,width=1)
    if kind=="N":
        d.point((10,7),fill=line)
        d.line((5,10,7,10),fill=line,width=1)
    elif kind=="B":
        d.line((14,5,10,9),fill=line,width=1)
    elif kind=="R":
        d.line((7,10,16,10),fill=line,width=1)
    elif kind=="K":
        d.line((9,13,15,13),fill=line,width=1)
    elif kind=="Q":
        d.line((8,12,16,12),fill=line,width=1)
    elif kind=="P":
        d.line((9,13,14,13),fill=line,width=1)
    return image.resize((SIZE,SIZE),Image.Resampling.NEAREST)


# Six bold hand-authored letterforms, avoiding platform font dependencies.
LETTERS = {
    "K":[[(93,65),(93,165)],[(159,65),(93,122),(163,165)]],
    "Q":[[(99,66),(153,66),(167,83),(167,146),(152,162),(101,162),(86,146),(86,83),(99,66)],[(137,141),(171,174)]],
    "R":[[(91,165),(91,66),(150,66),(166,82),(166,107),(150,122),(92,122)],[(132,122),(168,165)]],
    "B":[[(91,165),(91,66),(147,66),(163,81),(163,104),(148,116),(91,116)],[(148,116),(168,131),(168,148),(151,165),(91,165)]],
    "N":[[(91,165),(91,65),(165,165),(165,65)]],
    "P":[[(91,165),(91,66),(150,66),(166,82),(166,108),(150,123),(91,123)]],
}


def notation_tile(kind,color):
    white=color==WHITE
    img=Image.new("RGBA",(SIZE,SIZE),(0,0,0,0))
    d=ImageDraw.Draw(img)
    d.rounded_rectangle((24,27,232,236),radius=27,fill="#b39e76" if white else "#a6b7bd")
    d.rounded_rectangle((25,19,231,225),radius=26,fill="#f4ecd9" if white else "#253645",
                        outline="#584d3c" if white else "#0e202e",width=5)
    d.rounded_rectangle((38,32,218,212),radius=20,outline="#c2b39d" if white else "#7e9caa",width=4)
    ink="#574a37" if white else "#ecf2f3"
    for line in LETTERS[kind]:
        d.line(line,fill=ink,width=16,joint="curve")
        for x,y in (line[0],line[-1]):
            d.ellipse((x-8,y-8,x+8,y+8),fill=ink)
    d.line((94,190,162,190),fill="#b89d69" if white else "#8da9b7",width=6)
    return img


def relief(kind,color,texture_provider):
    """Raised bevel relief with a distinct thick three-dimensional side face."""
    front=render_sculpture(kind,color,"Art Deco",texture_provider).resize((213,213),Image.Resampling.LANCZOS)
    img=Image.new("RGBA",(SIZE,SIZE),(0,0,0,0))
    mask=front.getchannel("A")
    white=color==WHITE
    for depth in range(17,0,-1):
        # Hand-stacked extrusion with a darker side and light reflecting on the bevel.
        value=107+depth*3 if white else 26+depth*2
        tint=(value+14,value+4,max(0,value-13)) if white else (value,value+8,value+17)
        side=Image.new("RGBA",front.size,(*tint,255))
        side.putalpha(mask)
        img.alpha_composite(side,(13+depth,9+depth))
    img.alpha_composite(front,(13,9))
    return img


def render_additional(kind,color,style,texture_provider):
    """Entry point for original non-legacy styles. Raster art remains scalable."""
    if style=="Heraldic":
        return heraldic(kind,color,texture_provider)
    if style=="Retro Pixel":
        return pixel_art(kind,color)
    if style=="Notation Tiles":
        return notation_tile(kind,color)
    if style=="Relief":
        return relief(kind,color,texture_provider)
    return render_sculpture(kind,color,style,texture_provider)
