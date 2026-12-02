"""Recolour all 123 original screens, add 18 original vehicle illustrations.
The original binary is an immutable art source, not executed or modified.
Output: indexed DIB resources suitable for Windows 7 on a 2 GB laptop."""
from pathlib import Path
import collections, struct, zipfile, io, math
from PIL import Image, ImageDraw, ImageFont

OUT=Path("build/assets")
OUT.mkdir(parents=True,exist_ok=True)
BG=(23,30,39); CARD=(35,44,55); BAR=(48,61,73)
INK=(220,226,230); SUB=(154,171,184)
WIDTH,HEIGHT=800,480
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def recolor(im, palette, index):
    mode = 1 if 6 <= index < 14 else 0
    counts=collections.Counter(im.getdata())
    dominant=[tuple(palette[i*3:i*3+3]) for i,_ in counts.most_common(3)]
    edge=dominant[1]
    # The original full-screen card, border/title and text colors.
    exact={(248,245,238):CARD,edge:BG,(66,74,78):INK,(85,102,119):SUB,
           (231,235,238):(44,56,67),(231,236,239):(44,56,67),
           (233,229,219):BAR,(237,233,224):BAR,(232,223,227):BAR}
    # Piano's whites remain muted and dark keys are still visually distinct.
    if mode==1:
        exact[(241,243,246)]=(192,200,203)
        exact[(60,70,92)]=(61,76,94)
        exact[(216,220,227)]=(113,127,141)
    # A light letter tile was often the second-largest color; separate it from the margin.
    mapped=[]
    for i in range(256):
        c=tuple(palette[i*3:i*3+3])
        if c in exact: out=exact[c]
        else:
            r,g,b=c
            # Reconstruct anti-aliased neutral text and border edges while retaining saturated art.
            spread=max(c)-min(c); avg=sum(c)/3
            if spread<28 and 180<=avg<=249:
                q=(avg-180)/69
                out=tuple(round(CARD[j]+(BG[j]-CARD[j])*q) for j in range(3))
            elif spread<35 and avg<155:
                out=tuple(round(v*.40+INK[j]*.60) for j,v in enumerate(c))
            elif avg>230:
                out=tuple(round(v*.77) for v in c)
            else:
                out=tuple(round(v*.94+12) for v in c)
        mapped.extend(out)
    # Keep darker object details (eyes, wheels, piano numbers) in the art region.
    # Text in the title/footer gets the light foreground above.
    art_palette = mapped.copy()
    if index < 14 or 25 <= index <= 31 or 101 <= index <= 108:
        for i in range(256):
            c = tuple(palette[i*3:i*3+3])
            if max(c)-min(c)<35 and sum(c)/3<155 and c not in ((85,102,119),):
                art_palette[i*3:i*3+3] = [round(v*.85+9) for v in c]
        if mode==1:
            for i in range(256):
                c=tuple(palette[i*3:i*3+3])
                if max(c)-min(c)<35 and 155<=sum(c)/3<225 and c not in exact:
                    art_palette[i*3:i*3+3] = [round(v*.75) for v in c]
    art=im.crop((0,65,640,290))
    art.putpalette(art_palette)
    im.putpalette(mapped)
    result=im.convert("RGB")
    result.paste(art.convert("RGB"),(0,65))
    return result.resize((WIDTH,HEIGHT),Image.Resampling.LANCZOS)

def save(im,index):
    # Fixed 8-bit storage keeps the final PE below the updater's 96 MiB cap.
    im.quantize(colors=256,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE).save(OUT/f"{index}.bmp")

with zipfile.ZipFile("game/LittleKeys.zip") as z:
    raw=z.read("LittleKeys.exe")
header=struct.pack("<IiiHH",40,640,-384,1,8)
positions=[]; start=0
while True:
    pos=raw.find(header,start)
    if pos<0:break
    positions.append(pos);start=pos+1
if len(positions)!=123:raise SystemExit(f"Expected 123 legacy DIBs, found {len(positions)}")
for j,p in enumerate(positions):
    if p+1064+640*384>len(raw):raise SystemExit("Truncated DIB")
    pal=raw[p+40:p+1064]
    rgb=[v for i in range(0,1024,4) for v in (pal[i+2],pal[i+1],pal[i])]
    im=Image.frombytes("P",(640,384),raw[p+1064:p+1064+640*384])
    save(recolor(im,rgb,j),j)

# Vehicle art: supersampled, layered silhouettes with rounded edges, muted highlights,
# a consistent ground shadow, distinct windows, wheels and identifying details.
S=2
names=["Легкова машина","Автобус","Вантажівка","Пожежна машина","Поліцейська машина",
       "Трактор","Екскаватор","Швидка допомога","Мотоцикл","Велосипед",
       "Потяг","Метро","Трамвай","Літак","Вертоліт","Корабель","Човен","Ракета"]
palette=["#bb858a","#c2a570","#789caf","#ad7477","#829eb9","#8ca68b","#c3a36b",
         "#c0c6c0","#a38bb0","#8eaeaa","#82a39b","#8c9fb7","#b49577","#8daac3",
         "#90a394","#8a9eb6","#b59783","#b69da9"]
def vehicle(kind):
    im=Image.new("RGB",(WIDTH*S,HEIGHT*S),BG);d=ImageDraw.Draw(im)
    def box(b):return tuple(round(x*S) for x in b)
    def rr(b,r,c,outline=None,w=2):d.rounded_rectangle(box(b),radius=round(r*S),fill=c,outline=outline,width=w*S)
    def ell(b,c,outline=None,w=2):d.ellipse(box(b),fill=c,outline=outline,width=w*S)
    def poly(p,c):d.polygon([(round(x*S),round(y*S)) for x,y in p],fill=c)
    def line(p,c,w=5):d.line([(round(x*S),round(y*S)) for x,y in p],fill=c,width=w*S,joint="curve")
    def label(t,y,size,c=INK,bold=False):d.text((400*S,y*S),t,font=ImageFont.truetype(BOLD if bold else FONT,size*S),fill=c,anchor="mm")
    rr((17,12,783,468),23,CARD);rr((35,27,765,66),18,BAR)
    label("ТРАНСПОРТ",46,19,SUB,True)
    label(names[kind],414,32,INK,True);label("Натискай будь-яку клавішу або мишку!",447,15,SUB)
    ell((145,341,655,365),"#202a35")
    c=palette[kind];glass="#9bb7c5";glass2="#c2d0d5";dark="#26343e";rim="#9daeb7";edge="#526878"
    def wheel(x,y,r=32):
        ell((x-r,y-r,x+r,y+r),dark,"#54616b",2)
        ell((x-r*.53,y-r*.53,x+r*.53,y+r*.53),rim)
        ell((x-r*.19,y-r*.19,x+r*.19,y+r*.19),"#53616a")
    def window(b):rr(b,7,glass,edge,2);line([(b[0]+7,b[1]+8),(b[2]-7,b[1]+8)],glass2,2)
    def light(x,y):rr((x,y,x+16,y+11),4,"#d4c49d")
    def car(special=False):
        poly([(224,252),(288,181),(474,181),(552,252)],c)
        rr((175,241,625,321),31,c);poly([(291,194),(377,194),(377,241),(251,241)],glass)
        poly([(392,194),(466,194),(521,241),(392,241)],glass)
        line([(384,195),(384,302)],edge,3);rr((404,261,435,267),3,dark)
        rr((184,304,616,321),7,edge);wheel(273,319);wheel(531,319);light(603,260)
        if special:
            rr((360,167,441,181),5,"#798fa9");rr((361,167,398,180),5,"#b47a82")
            if kind==4:rr((333,272,477,288),4,"#d0d8d6");label("ПОЛІЦІЯ",280,12,dark,True)
    def truck(fire=False,ambulance=False):
        rr((173,188,462,304),12,c);rr((455,219,609,319),15,c)
        window((476,229,564,265));rr((170,302,617,326),7,edge);wheel(248,326);wheel(535,326)
        light(589,277)
        if fire:
            for i in range(3):rr((190+i*86,218,263+i*86,292),4,"#8d9297",edge)
            line([(188,176),(490,176)],"#b6bdc2",8)
            for x in range(204,490,30):line([(x,165),(x,187)],"#b6bdc2",4)
            rr((490,204,540,216),4,"#b0829a")
        elif ambulance:
            rr((196,200,442,298),9,"#bbc5c7")
            rr((292,220,321,277),2,"#ac777d");rr((278,234,336,263),2,"#ac777d")
            rr((488,204,540,216),4,"#809cb5")
        else:
            for x in range(198,450,42):line([(x,200),(x,291)],edge,2)
    if kind in (0,4):car(kind==4)
    elif kind in (2,3,7):truck(kind==3,kind==7)
    elif kind in (1,10,11,12):
        rr((160,185,640,322),25,c)
        rr((169,287,631,320),8,edge)
        for i in range(5):window((180+i*91,204,250+i*91,263))
        if kind in (11,12):
            line([(323,197),(323,310)],dark,3);line([(477,197),(477,310)],dark,3)
        if kind==12:line([(354,183),(399,143),(444,183)],rim,5);line([(260,143),(535,143)],edge,3)
        if kind==10:
            rr((157,171,640,188),6,edge);rr((169,147,214,177),5,edge)
        if kind in (10,11,12):
            for x in (215,340,468,594):wheel(x,325,20)
            line([(155,348),(647,348)],"#71818b",4)
        else:wheel(259,324);wheel(546,324)
        light(611,274)
    elif kind==5:
        rr((315,176,466,286),13,c);window((334,188,446,240))
        rr((426,243,615,302),12,c);rr((578,198,590,251),4,edge)
        rr((218,269,615,316),15,c);wheel(320,304,54);wheel(554,323,31);light(591,257)
    elif kind==6:
        rr((176,304,491,345),21,dark,edge,3)
        for x in (217,272,327,382,440):wheel(x,324,15)
        rr((212,248,492,304),12,c);rr((266,170,391,260),11,c);window((280,181,375,235))
        line([(413,260),(493,153),(581,225)],c,23)
        line([(581,225),(618,306)],edge,13)
        poly([(591,292),(645,302),(635,339),(576,338)],c)
        ell((482,142,505,165),edge);ell((569,214,591,237),edge)
    elif kind in (8,9):
        wheel(252,311,48);wheel(549,311,48)
        line([(252,311),(332,219),(417,310),(252,311)],c,9)
        line([(417,310),(499,220),(549,311),(417,310)],c,9)
        line([(332,219),(312,202)],edge,7);rr((287,193,353,204),5,dark)
        line([(499,220),(480,174),(517,169)],edge,7)
        if kind==8:
            rr((332,222,462,265),15,c);rr((361,259,437,306),10,edge);rr((440,206,512,222),7,dark)
        else:ell((400,293,434,327),edge);line([(417,310),(436,330)],rim,4)
    elif kind in (13,14):
        if kind==13:
            rr((177,225,632,276),25,c);poly([(342,244),(251,137),(309,137),(430,244)],c)
            poly([(374,250),(502,324),(435,324),(314,265)],c);poly([(200,227),(163,179),(198,179),(256,230)],c)
            for x in range(315,573,49):ell((x,237,x+18,254),glass2)
            window((590,232,616,250))
        else:
            rr((290,224,580,310),39,c);rr((162,256,320,273),7,c)
            poly([(170,255),(148,210),(171,210),(213,263)],c)
            window((468,239,550,277));window((380,239,449,277))
            line([(420,224),(420,181)],rim,8);line([(225,181),(617,181)],rim,8)
            line([(345,310),(330,334),(548,334),(533,310)],edge,7)
            line([(158,223),(158,270)],rim,5)
    elif kind in (15,16):
        poly([(177,281),(630,281),(570,344),(241,344)],c)
        rr((283,226,536,281),10,"#a4b2b7");rr((340,190,490,228),8,"#a4b2b7")
        for x in (305,363,421,479):window((x,237,x+35,264))
        if kind==15:
            rr((390,155,432,192),5,edge);rr((388,151,434,160),4,"#b18185")
            for x in (230,290,350,410,470,530):ell((x,296,x+15,311),glass2)
        else:
            line([(399,191),(399,132)],rim,5);poly([(405,134),(405,187),(497,187)],"#c3b18d")
        for x in range(178,620,74):line([(x,356),(x+40,356)],"#67879a",4)
    else:
        rr((350,149,450,312),42,c);poly([(350,193),(400,117),(450,193)],c)
        poly([(350,244),(311,323),(359,304)],edge);poly([(450,244),(489,323),(441,304)],edge)
        ell((373,192,427,246),glass,edge,4);rr((368,300,432,318),9,edge)
        poly([(379,318),(400,360),(421,318)],"#bc9d76")
    return im.resize((WIDTH,HEIGHT),Image.Resampling.LANCZOS)

for i in range(18):save(vehicle(i),123+i)
# Asset ids are consecutive and verified at build time.
with open("build/assets.rc","w",encoding="ascii") as f:
    for j in range(141):f.write(f'{1000+j} BITMAP "assets/{j}.bmp"\n')
assert len(list(OUT.glob("*.bmp")))==141
# Preview contact sheet for QA, not included in game.
preview=Image.new("RGB",(960,6*144),BG)
for n in range(18):
    tile=vehicle(n).resize((320,192),Image.Resampling.LANCZOS)
    preview.paste(tile.resize((240,144)),((n%4)*240,(n//4)*144))
preview.crop((0,0,960,720)).save("build/transport-preview.png")
