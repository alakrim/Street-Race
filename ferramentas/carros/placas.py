import os
RAIZ=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'));FONTES=os.environ.get('GIRO_FONTES','fontes')
from PIL import Image,ImageDraw,ImageFont
import os,sys
P=[('SP - VILA NOVA','GDR 2000'),('SP - VILA NOVA','GDR 2001'),('SP - VILA NOVA','GDR 1976'),('MG - BETIM','GDR 1983'),('MG - BETIM','GDR 1996'),('SP - S J DOS CAMPOS','GDR 1989'),('SP - S B DO CAMPO','GDR 1969')]
W,H=512,166;S=Image.new('RGB',(W,H*len(P)));B='/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf'
B=B if os.path.exists(B) else '/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'
for i,(c,n) in enumerate(P):
    a=Image.new('RGB',(W,H),(196,199,201));d=ImageDraw.Draw(a);d.rounded_rectangle((5,5,W-6,H-6),14,outline=(22,22,24),width=5)
    f=ImageFont.truetype(B,23);w=d.textlength(c,font=f);d.rectangle((W/2-w/2-8,13,W/2+w/2+8,41),outline=(70,70,72),width=1);d.text((W/2,27),c,font=f,fill=(25,25,27),anchor='mm')
    f=ImageFont.truetype(B,112);l,num=n.split();d.text((26,98),l,font=f,fill=(18,18,20),anchor='lm');d.text((W-24,98),num,font=f,fill=(18,18,20),anchor='rm');d.ellipse((W/2-32,91,W/2-18,105),fill=(18,18,20))
    for x in(40,W-40): d.ellipse((x-5,22,x+5,32),fill=(120,120,122))
    S.paste(a,(0,H*i))
S.save(RAIZ+'/mundo/carros/placas.png')
