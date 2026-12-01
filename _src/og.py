from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageEnhance, ImageFilter
I='/home/claude/cbp/site/img/'
F='/usr/share/fonts/opentype/inter/Inter-Black.otf'; FB='/usr/share/fonts/opentype/inter/Inter-Bold.otf'; FS='/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
NAVY=(15,42,71); GOLD=(224,164,58)
W,H=1200,630
src=Image.open(I+'hero.jpg').convert('RGB'); sw,sh=src.size; src=src.crop((0,int(sh*.04),sw,sh))
bg=ImageOps.fit(src,(W,H),Image.LANCZOS,centering=(0.75,0.5))
# dark gradient from left
grad=Image.new('L',(W,1)); 
for x in range(W): grad.putpixel((x,0),int(max(0,min(255,255-max(0,x-420)*0.55))))
grad=grad.resize((W,H)); shade=Image.new('RGB',(W,H),NAVY)
img=Image.composite(shade,bg,grad)
d=ImageDraw.Draw(img)
logo=Image.open(I+'logo.jpg').convert('RGB').resize((96,96)); m=Image.new('L',(96,96),0); ImageDraw.Draw(m).ellipse((0,0,95,95),fill=255)
img.paste(logo,(64,56),m)
d.text((178,74),'CB',font=ImageFont.truetype(F,44),fill=(255,255,255))
d.text((178+d.textlength('CB ',font=ImageFont.truetype(F,44)),74),'Painting',font=ImageFont.truetype(F,44),fill=GOLD)
y=200
for line in ['Painting & staining','in Trophy Club &','North DFW']:
    d.text((64,y),line,font=ImageFont.truetype(F,66),fill=(255,255,255)); y+=78
d.text((64,y+18),'Fences · Garage doors · Exteriors · Interiors',font=ImageFont.truetype(FS,28),fill=(205,216,230))
# pill
t='Free estimates  ·  817-668-2727'; f=ImageFont.truetype(FB,30); w=d.textlength(t,font=f)
d.rounded_rectangle((64,H-100,64+w+56,H-40),radius=30,fill=GOLD); d.text((92,H-90),t,font=f,fill=NAVY)
img.save(I+'og.jpg',quality=88,optimize=True)
# apple touch icon
logo.resize((180,180)).save(I+'apple-touch-icon.png')
