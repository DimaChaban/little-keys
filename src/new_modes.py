"""Flags and persistent side character, all built offline from vendored vectors."""
from pathlib import Path
import hashlib, json, subprocess, io
from PIL import Image, ImageDraw, ImageFont
from art import Art, BG, CARD, BAR, INK, SUB, EDGE, FONT

ROOT=Path(__file__).parent
FLAGS=[]
for p in range(1,4):
    FLAGS.extend(json.loads((ROOT/f"flags-{p}.json").read_text(encoding="utf-8")))
EXPECTED="ua es gb fr de it pl pt us ca br jp cn tr se no fi ro md eu".split()
assert [r["code"] for r in FLAGS]==EXPECTED
for r in FLAGS:
    data=r["svg"].encode("utf-8")
    assert hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()==r["sha"],r["code"]

def flag_screen(i):
    row=FLAGS[i]
    a=Art("ПРАПОРИ","Натискай будь-яку клавішу або мишку")
    a.shadow(320,286,300)
    # Keep vector symbols and original flag colours intact; neutral frame and dark surround.
    a.rr((181,72,459,283),13,"#263546",EDGE)
    png=subprocess.run(["rsvg-convert","-w","780","-h","585"],input=row["svg"].encode("utf-8"),check=True,stdout=subprocess.PIPE,timeout=20).stdout
    with Image.open(io.BytesIO(png)) as source:
        assert source.size==(780,585)
        a.im.paste(source.convert("RGB"),(190*3,80*3))
    a.name(row["name"])
    return a.finish()

def companion():
    # One independent 240x480 asset, reused for every mode including the pause screen.
    s=3
    im=Image.new("RGB",(240*s,480*s),BG); d=ImageDraw.Draw(im)
    def b(x):return tuple(round(v*s) for v in x)
    def rr(x,r,c,o=None,w=2):d.rounded_rectangle(b(x),radius=round(r*s),fill=c,outline=o,width=w*s)
    def el(x,c,o=None,w=2):d.ellipse(b(x),fill=c,outline=o,width=w*s)
    def poly(p,c):d.polygon([b(x) for x in p],fill=c)
    def line(p,c,w=3):d.line([b(x) for x in p],fill=c,width=w*s,joint="curve")
    def arc(x,a,z,c,w=3):d.arc(b(x),a,z,fill=c,width=w*s)
    def text(t,x,y,size,c=INK,bold=False):d.text(b((x,y)),t,font=ImageFont.truetype(FONT+("-Bold" if bold else "")+".ttf",size*s),fill=c,anchor="mm")
    rr((8,13,232,467),24,CARD)
    rr((21,35,219,90),21,BAR)
    text("Привіт, Даня!",120,62,20,INK,True)
    # Quiet accent stars and grounding shadow.
    el((44,405,197,428),"#263342")
    for x,y,r in [(36,145,5),(204,124,5),(192,383,4)]:
        poly([(x,y-r),(x+r*.3,y-r*.3),(x+r,y),(x+r*.3,y+r*.3),(x,y+r),(x-r*.3,y+r*.3),(x-r,y),(x-r*.3,y-r*.3)],"#a4b7c1")
    skin="#d4ae93"; skin_shadow="#b88d76"; hair="#665247"; hair_light="#92745c"
    shirt="#88a8bb";shirt_dark="#607f95";pants="#647a91";pants_dark="#4c6178"
    # Shoes, trousers, torso, waving arm.
    rr((70,337,112,402),13,pants_dark);rr((126,337,168,402),13,pants_dark)
    rr((70,331,111,389),12,pants);rr((127,331,168,389),12,pants)
    rr((58,386,113,415),13,"#596775");rr((126,386,181,415),13,"#596775")
    rr((58,405,113,416),5,"#b8c2c7");rr((126,405,181,416),5,"#b8c2c7")
    line([(86,390),(101,390)],"#9daab2",3);line([(138,390),(153,390)],"#9daab2",3)
    line([(79,274),(51,309),(51,333)],skin_shadow,23)
    line([(79,270),(54,306),(54,330)],skin,18);el((42,321,65,344),skin)
    line([(157,273),(184,251),(192,218)],skin_shadow,23)
    line([(157,270),(183,248),(191,215)],skin,18)
    el((180,197,202,223),skin);line([(184,210),(180,193)],skin,7);line([(190,205),(190,184)],skin,7);line([(197,208),(201,191)],skin,7)
    rr((73,254,168,347),25,shirt_dark);rr((75,249,166,337),24,shirt)
    rr((61,260,90,286),11,shirt_dark);rr((151,258,180,282),10,shirt_dark)
    line([(84,331),(155,331)],"#a3bdc9",3)
    rr((108,229,133,260),8,skin_shadow);rr((110,225,132,253),8,skin)
    # Face, ears, soft hair silhouette.
    el((58,163,86,203),skin_shadow);el((155,163,182,203),skin_shadow)
    el((64,165,83,194),skin);el((158,165,176,194),skin)
    el((66,119,174,242),skin_shadow);el((70,116,170,235),skin)
    el((65,103,175,182),hair)
    poly([(71,149),(80,119),(99,111),(122,116),(151,107),(171,126),(170,159),(151,144),(127,139),(108,151),(91,143)],hair)
    arc((81,108,158,151),192,320,hair_light,5)
    line([(88,130),(103,121),(120,125)],hair_light,4)
    for x in (100,141):
        arc((x-10,158,x+10,170),200,340,"#846656",3)
        el((x-6,176,x+6,190),"#38424b");el((x-4,176,x,181),"#e0e4e3")
    el((84,196,98,204),"#c59286");el((145,196,159,204),"#c59286")
    arc((114,180,128,201),350,100,skin_shadow,2)
    arc((106,198,136,219),0,180,"#916756",3)
    # Small decorative pocket, no flashing or animation.
    rr((133,284,151,302),4,"#9cb7c5");line([(135,289),(149,289)],shirt_dark,2)
    return im.resize((240,480),Image.Resampling.LANCZOS)
