import sys
from PIL import Image, ImageOps, ImageEnhance, ImageFilter, ImageDraw, ImageFont
S='/mnt/user-data/uploads/Downloads/'; OUT='/home/claude/cbp/site/img/'
F='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'; FS='/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
NAVY=(15,42,71); GOLD=(224,164,58)
def enhance(im):
    im=ImageOps.autocontrast(im.convert('RGB'),cutoff=1)
    im=ImageEnhance.Color(im).enhance(1.1); im=ImageEnhance.Contrast(im).enhance(1.05)
    return im.filter(ImageFilter.UnsharpMask(radius=2,percent=60,threshold=3))
def fit(im,w,h):
    return ImageOps.fit(im,(w,h),Image.LANCZOS,centering=(0.5,0.5))
def tile(f,box):
    im=Image.open(S+f); W,H=im.size
    return im.crop((int(box[0]*W),int(box[1]*H),int(box[2]*W),int(box[3]*H)))
def pill(d,xy,text,bg,fg):
    fnt=ImageFont.truetype(F,34); x,y=xy
    w=d.textlength(text,font=fnt)
    d.rounded_rectangle((x,y,x+w+44,y+60),radius=30,fill=bg); d.text((x+22,y+10),text,font=fnt,fill=fg)
def ba(before,after,title,sub,out,W=1600,H=900):
    bh=H-120; half=W//2
    canvas=Image.new('RGB',(W,H),NAVY)
    canvas.paste(fit(enhance(before),half-3,bh),(0,0)); canvas.paste(fit(enhance(after),half-3,bh),(half+3,0))
    d=ImageDraw.Draw(canvas)
    pill(d,(28,28),'BEFORE',(255,255,255),NAVY); pill(d,(half+31,28),'AFTER',GOLD,NAVY)
    logo=Image.open(OUT+'logo.jpg').convert('RGB').resize((84,84))
    m=Image.new('L',(84,84),0); ImageDraw.Draw(m).ellipse((0,0,83,83),fill=255)
    canvas.paste(logo,(28,bh+18),m)
    d.text((132,bh+20),title,font=ImageFont.truetype(F,40),fill=(255,255,255))
    d.text((132,bh+70),sub,font=ImageFont.truetype(FS,26),fill=(200,212,226))
    d.text((W-28,bh+60),'817-668-2727',font=ImageFont.truetype(F,34),fill=GOLD,anchor='rm')
    canvas.save(OUT+out,quality=82,optimize=True,progressive=True); return canvas
ba(tile('cbpaint-02.jpg',(0,0,1,.5)),tile('cbpaint-03.jpg',(0,0,1,.5)),'Cedar fence staining','Washed, prepped and stained','ba-fence.jpg')
ba(tile('cbpaint-06.jpg',(0,0,1,.5)),tile('cbpaint-06.jpg',(0,.53,1,1)),'Garage door painting','Tan to modern black','ba-garage-paint.jpg')
ba(tile('cbpaint-05.jpg',(0,0,.497,.86)),tile('cbpaint-05.jpg',(.503,0,1,.86)),'Garage door staining','Faded wood brought back','ba-garage-stain.jpg')
# cleaned single hero shots
for f,o in [('cbpaint-01.jpg','hero.jpg')]:
    im=enhance(Image.open(S+f)); im.thumbnail((1800,1800)); im.save(OUT+o,quality=80,optimize=True,progressive=True)
