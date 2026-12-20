from PIL import Image,ImageDraw,ImageFont
font="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def placa(texto,cor,tinta,tam=(512,96)):
    im=Image.new("RGB",tam,cor)
    d=ImageDraw.Draw(im)
    for t in range(int(tam[1]*.83),10,-1):
        f=ImageFont.truetype(font,t)
        if f.getlength(texto)<tam[0]*.91:
            break
    d.text((tam[0]/2,tam[1]*.48),texto,font=f,anchor="mm",fill=tinta)
    return im

im=placa("GIR 1A60","#ededde","#192226",(320,90))
d=ImageDraw.Draw(im)
d.rectangle((0,0,320,17),fill="#244686")
d.text((160,8),"B R A S I L",font=ImageFont.truetype(font,14),fill="white",anchor="mm")
im.save("mundo/placa.png")
lojas=[
 ("BORRACHARIA","#ecb941","#28201d"),("AUTO PEÇAS","#ba4734","#fff0cb"),
 ("MERCEARIA SÃO JOSÉ","#257576","white"),("BAR DO ZÉ","#f4e3bf","#b22c19"),
 ("OFICINA  •  24H","#26383e","#f4c335"),("PADARIA UNIÃO","#954224","#fff2b0"),
 ("VILA NOVA   ↗","#256052","white"),("CENTRO   ↑","#245385","white"),
 ("› › › › › ›","#ffbd27","#16191b"),("‹ ‹ ‹ ‹ ‹ ‹","#ffbd27","#16191b"),
 ("VILA NOVA","#151a1e","#e1ff39"),("L O M B A D A","#ffb822","#221e18")]
atlas=Image.new("RGB",(512,len(lojas)*96))
for i,args in enumerate(lojas):
    atlas.paste(placa(*args),(0,i*96))
atlas.save("mundo/lojas.png")
