"""Original Little Keys art. 640x384 logical hit map; supersampled to 800x480."""
from PIL import Image, ImageDraw, ImageFont
from math import sin,cos,pi
S=3
BG='#263342';CARD='#344252';BAR='#435466';INK='#e5ebee';SUB='#bac8d0';EDGE='#6e8596'
COL=['#bc858c','#85a9bc','#9cb69a','#c9ad76','#ae98bf','#83b2ae']
NAMES=['Рожеве коло','Блакитний квадрат','Зелений трикутник','Жовтий прямокутник','Фіолетова зірка','Бірюзовий ромб']
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans'
def shade(c,k):
    c=c.lstrip('#'); return '#'+''.join(f'{max(0,min(255,round(int(c[i:i+2],16)*k))):02x}' for i in (0,2,4))
class Art:
    def __init__(self,title,footer='Натискай будь-яку клавішу або мишку'):
        self.im=Image.new('RGB',(640*S,384*S),BG); self.d=ImageDraw.Draw(self.im)
        self.rr((12,10,628,374),21,CARD);self.rr((26,22,614,54),14,BAR)
        self.txt(title,320,38,15,SUB,True);self.txt(footer,320,352,13,SUB)
    def b(self,b):return tuple(round(v*S) for v in b)
    def rr(self,b,r,c,o=None,w=2):self.d.rounded_rectangle(self.b(b),round(r*S),fill=c,outline=o,width=w*S)
    def el(self,b,c,o=None,w=2):self.d.ellipse(self.b(b),fill=c,outline=o,width=w*S)
    def poly(self,p,c):self.d.polygon([self.b(v) for v in p],fill=c)
    def line(self,p,c,w=3):self.d.line([self.b(v) for v in p],fill=c,width=w*S,joint='curve')
    def arc(self,b,a,z,c,w=3):self.d.arc(self.b(b),a,z,fill=c,width=w*S)
    def txt(self,t,x,y,n,c=INK,bold=False):
        self.d.text(self.b((x,y)),t,font=ImageFont.truetype(FONT+('-Bold' if bold else '')+'.ttf',n*S),fill=c,anchor='mm')
    def name(self,t):self.txt(t,320,321,28,INK,True)
    def shadow(self,x,y,w):self.el((x-w/2,y-8,x+w/2,y+8),'#1b2430')
    def ball(self,x,y,r,c):
        self.el((x-r,y-r,x+r,y+r),shade(c,.70));self.el((x-r+3,y-r+2,x+r-4,y+r-8),c)
        self.arc((x-r+8,y-r+7,x+r-13,y+r-12),195,280,shade(c,1.19),max(2,round(r/12)))
    def shape(self,j,x,y,r,c=None):
        c=c or COL[j]; dark=shade(c,.72)
        if j==0:self.ball(x,y,r,c);return
        if j in (1,3):
            h=r if j==1 else r*.64
            self.rr((x-r,y-h+5,x+r,y+h+5),9,dark);self.rr((x-r,y-h,x+r,y+h-5),9,c)
            self.line([(x-r+11,y-h+9),(x+r-11,y-h+9)],shade(c,1.16),3);return
        if j==2:p=[(x,y-r),(x-r,y+r*.8),(x+r,y+r*.8)]
        elif j==4:p=[(x+sin(i*pi/5)*r*(1 if i%2==0 else .44),y-cos(i*pi/5)*r*(1 if i%2==0 else .44)) for i in range(10)]
        else:p=[(x,y-r),(x+r,y),(x,y+r),(x-r,y)]
        self.poly([(a,b+5) for a,b in p],dark);self.poly(p,c)
        self.line([p[1],p[0],p[-1]],shade(c,1.15),3)
    def finish(self):return self.im.resize((800,480),Image.Resampling.LANCZOS)

def animal(j):
    a=Art('ТВАРИНИ');a.shadow(320,282,260)
    fur=['#bf9b78','#b9a2c2','#c6b7a3','#b7a3aa','#a8aba0','#c8ae77'][j]; dark=shade(fur,.67); light=shade(fur,1.17); nose='#303844'
    a.el((222,177,418,280),dark);a.el((234,175,406,272),fur)
    a.el((239,249,302,282),light);a.el((338,249,401,282),light)
    if j==0:
        a.el((205,105,274,236),dark);a.el((366,105,435,236),dark)
    elif j==1:
        for p in [[(237,159),(233,75),(300,123)],[(403,159),(407,75),(340,123)]]:a.poly(p,dark)
        a.poly([(246,133),(245,94),(281,125)],'#b78d99');a.poly([(394,133),(395,94),(359,125)],'#b78d99')
    elif j==2:
        for x in (267,373):a.el((x-25,63,x+25,166),dark);a.el((x-15,76,x+15,151),'#b9919e')
    elif j==3:
        for x in (232,408):a.el((x-24,99,x+24,155),dark);a.el((x-14,109,x+14,144),'#c4939f')
    elif j==4:
        a.el((213,113,267,166),dark);a.el((373,113,427,166),dark)
        a.poly([(260,126),(249,84),(287,117)],'#c6b49b');a.poly([(380,126),(391,84),(353,117)],'#c6b49b')
    else:
        a.poly([(294,114),(304,82),(321,106),(338,82),(347,116)],'#b68b73')
    a.el((235,107,405,245),dark);a.el((240,104,400,236),fur);a.arc((249,111,390,229),195,285,light,4)
    if j==4:
        a.el((247,116,291,164),'#676c69');a.el((352,166,394,209),'#676c69')
    for x in (285,355):
        a.el((x-10,153,x+10,176),nose);a.el((x-5,155,x,161),'#e1e3df')
    if j==5:
        a.poly([(294,183),(346,183),(320,211)],'#b98f5f');a.line([(294,183),(346,183)],'#dfbd83',3)
        a.el((232,200,273,250),dark);a.el((367,200,408,250),dark)
    elif j==3:
        a.el((285,180,355,218),'#c995a0',dark);a.el((302,191,311,204),nose);a.el((329,191,338,204),nose)
    else:
        a.el((276,175,364,228),light);a.el((309,181,331,195),nose);a.line([(320,195),(320,204)],nose,2)
        a.arc((299,195,320,215),0,100,nose,2);a.arc((320,195,341,215),80,180,nose,2)
        if j in (1,2):
            for k in range(2):a.line([(281,196+k*9),(245,190+k*14)],dark,2);a.line([(359,196+k*9),(395,190+k*14)],dark,2)
    a.name(['Песик','Котик','Кролик','Поросятко','Корівка','Курчатко'][j]);return a.finish()

def fruit(j):
    a=Art('ФРУКТИ ТА ОВОЧІ');a.shadow(320,280,224)
    if j==0:
        c='#b97c84';a.el((237,126,334,275),shade(c,.72));a.el((306,126,403,275),shade(c,.72));a.el((242,124,338,263),c);a.el((302,124,398,263),c)
        a.line([(320,132),(328,98)],'#9a8069',8);a.el((326,91,380,116),'#9bb28c');a.arc((251,136,327,236),195,285,'#d7a1a5',5)
    elif j==1:
        a.ball(320,195,83,'#c4a06d');a.el((314,105,358,125),'#94ae8b')
        for x,y in [(286,162),(345,145),(370,187),(273,212),(330,237),(358,222)]:a.el((x,y,x+4,y+4),'#aa895f')
    elif j==2:
        a.arc((226,84,414,270),30,166,'#9b8559',42);a.arc((226,76,414,258),30,166,'#cbb67c',34);a.arc((234,78,408,254),42,155,'#e0ca94',5);a.rr((226,176,242,196),4,'#a48b64')
    elif j==3:
        a.ball(320,211,66,'#9bb28b');a.el((270,106,370,229),'#9bb28b');a.line([(320,115),(331,89)],'#8d7965',6);a.el((330,93,371,111),'#779c82');a.arc((282,119,355,230),190,265,'#bdd0ab',4)
    elif j==4:
        for x,y in [(283,137),(334,137),(258,180),(308,184),(360,179),(283,227),(334,227),(308,265)]:a.ball(x,y,31,'#a18bb8')
        a.line([(309,119),(321,91)],'#927e68',6);a.el((320,85,368,108),'#91aa83')
    elif j==5:
        a.poly([(260,144),(375,161),(302,278),(283,284)],'#986c57');a.poly([(262,139),(370,155),(298,274)],'#c39870')
        for x,y in [(287,177),(300,205),(311,231)]:a.line([(x,y),(x+18,y+4)],'#a87f60',4)
        for x,y in [(258,90),(303,81),(345,95)]:a.line([(314,152),(x,y)],'#90aa85',12)
    elif j==6:
        a.ball(320,202,79,'#b67e7f');a.poly([(320,125),(283,113),(299,135),(276,147),(315,140),(342,160),(341,137),(367,124),(334,129)],'#8eaa86')
    else:
        a.rr((222,156,418,242),43,'#648d82');a.rr((222,149,418,230),41,'#8eac8e');a.line([(248,170),(383,170)],'#b0c5a5',5)
        for x in range(246,405,24):a.el((x,195,x+5,200),'#6b9581')
    a.name(['Яблуко','Апельсин','Банан','Груша','Виноград','Морква','Помідор','Огірок'][j]);return a.finish()

def screen(i):
    if i<6:return animal(i)
    if i<14:
        n=i-6;a=Art('ПІАНІНО','Натисни клавішу або цифру 1–8');a.rr((49,93,591,275),17,'#1b2531',EDGE)
        for j in range(8):
            x=58+j*65.5;c=COL[j%6] if j==n else '#bdc9ce';a.rr((x,105,x+61,263),7,shade(c,.66));a.rr((x,105,x+61,253),7,c);a.txt(str(j+1),x+30,235,17,'#35424e',True)
        for j in [0,1,3,4,5]:x=58+(j+1)*65.5-16;a.rr((x,104,x+31,188),5,'#39495b');a.line([(x+5,111),(x+25,111)],'#536779',3)
        a.name(['До','Ре','Мі','Фа','Соль','Ля','Сі','До'][n]);return a.finish()
    if i<20:
        j=i-14;a=Art('КОЛЬОРИ ТА ФІГУРИ');a.shadow(320,278,220);a.shape(j,320,185,91);a.name(NAMES[j]);return a.finish()
    if i<25:raise ValueError('legacy transport slot')
    if i<32:
        a=Art('КУЛЬКИ','Натискай на кульки або клавіші');n=i-25
        for j,(x,y) in enumerate(zip([170,320,472,220,370,490],[125,116,132,230,224,246])):
            if j==n:
                for t in range(8):u=t*pi/4;a.line([(x+cos(u)*19,y+sin(u)*19),(x+cos(u)*35,y+sin(u)*35)],COL[j],4)
            else:a.ball(x,y,43,COL[j]);a.arc((x-31,y-32,x+31,y+31),190,265,'#d0d5d4',2)
        return a.finish()
    if i<91:
        j=i-32;uk='АБВГҐДЕЄЖЗИІЇЙКЛМНОПРСТУФХЦЧШЩЬЮЯ';en='ABCDEFGHIJKLMNOPQRSTUVWXYZ'
        words='Автобус Барабан Ведмідь Груша Ґудзик Дім Екран Єнот Жук Зебра Сир Іграшка Їжак Йогурт Кіт Літак Море Ніс Око Пес Риба Сонце Трактор Урок Фрукт Хмара Цукор Човен Шапка Щітка День Юла Яблуко'.split()
        ew='Apple Bus Cat Dog Egg Fish Goat Hat Ice Jam Key Lion Moon Nest Owl Pear Queen Rain Sun Train Umbrella Van Whale Xylophone Yacht Zebra'.split()
        c=(uk+en)[j];word=(words+ew)[j];a=Art('УКРАЇНСЬКА АБЕТКА' if j<33 else 'ENGLISH ALPHABET');col=COL[j%6]
        a.rr((163,76,477,278),25,'#1d2834',EDGE);a.txt(c,300,174,132,col,True);a.txt(c.lower(),423,220,38,SUB,True);a.name(word);return a.finish()
    if i<101:
        n=i-90;a=Art('ЛІЧБА','Рахуй предмети разом');a.rr((50,96,214,278),19,'#303d49');a.txt(str(n),132,186,101,INK,True)
        for j in range(n):a.ball(269+(j%5)*69,148+(j//5)*78,24,COL[j%6])
        a.name(['Один','Два','Три','Чотири','П’ять','Шість','Сім','Вісім','Дев’ять','Десять'][n-1]);return a.finish()
    if i<109:return fruit(i-101)
    if i<121:
        j=(i-109)//2;correct=[1,0,2,1,2,0][j];a=Art('ЗНАЙДИ ПАРУ','Обери однакову фігуру — мишка або 1–3');a.shape(j,320,121,52)
        opts=[(j+1)%6,(j+2)%6,(j+3)%6];opts[correct]=j
        for k,x in enumerate([175,320,465]):
            a.rr((x-62,199,x+63,315),13,'#3b514d' if (i-109)%2 and k==correct else BAR,'#8cae95' if (i-109)%2 and k==correct else EDGE);a.shape(opts[k],x,246,30);a.txt(str(k+1),x,299,15,SUB,True)
        return a.finish()
    if i==121:
        a=Art('МАЛЮВАННЯ','Малюй мишкою або натискай клавіші');a.rr((39,64,601,312),15,'#3c4b5c',EDGE);return a.finish()
    a=Art('ПЕРЕРВА','Час трохи відпочити');a.ball(320,177,75,'#c9bd91');a.el((323,96,421,208),CARD)
    for x,y,r in [(225,135,8),(401,119,6),(420,231,9),(230,233,5)]:a.poly([(x,y-r),(x+r*.3,y-r*.3),(x+r,y),(x+r*.3,y+r*.3),(x,y+r),(x-r*.3,y+r*.3),(x-r,y),(x-r*.3,y-r*.3)],'#a5b4bf')
    a.name('До зустрічі!');return a.finish()
