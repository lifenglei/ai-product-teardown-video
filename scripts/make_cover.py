#!/usr/bin/env python3
"""统一封面模板 16:9 白底版: 每天拆解一个AI产品 / 产品名 / 一句话 / 产品图标 / 程序员端哥
用法: make_cover.py <产品名> <一句话> <图标图路径> <输出路径> [头像图路径]
图标图可以是整张竖版封面图(自动裁中间图标区需传已裁好的图标更准)"""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=1920,1080
BOLD="/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
REG="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
def font(p,s):
    try: return ImageFont.truetype(p,s,index=0)
    except Exception: return ImageFont.truetype(p,s)
def rounded(img,r):
    m=Image.new("L",img.size,0); d=ImageDraw.Draw(m)
    d.rounded_rectangle([0,0,img.size[0]-1,img.size[1]-1],radius=r,fill=255)
    o=Image.new("RGBA",img.size,(0,0,0,0)); o.paste(img,(0,0),m); return o

name,sub,icon_path,out=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4]
avatar_path=sys.argv[5] if len(sys.argv)>5 else "/home/hatch/workspace/custom-skills/ai_product_teardown_video/assets/avatar.png"

img=Image.new("RGB",(W,H),(255,255,255)); d=ImageDraw.Draw(img,"RGBA")
BLACK=(17,17,17); GRAY=(90,90,90)
x=290  # safe zone: Bilibili 4:3 center crop keeps x 240..1680
d.text((x,100),"每天拆解",font=font(REG,56),fill=BLACK)
d.text((x,172),"一个AI产品",font=font(REG,56),fill=BLACK)
# product name auto-fit
size=150
while d.textlength(name,font=font(BOLD,size))>780 and size>70: size-=8
d.text((x,350),name,font=font(BOLD,size),fill=BLACK)
ss=48
while d.textlength(sub,font=font(REG,ss))>800 and ss>34: ss-=3
d.text((x,350+size+46),sub,font=font(REG,ss),fill=BLACK)
# icon right
icon=Image.open(icon_path).convert("RGB")
icon=icon.resize((500,500),Image.LANCZOS)
px,py=1130,285
shadow=Image.new("RGBA",(W,H),(0,0,0,0)); sd=ImageDraw.Draw(shadow)
sd.rounded_rectangle([px+10,py+16,px+510,py+516],radius=100,fill=(0,0,0,45))
img=Image.alpha_composite(img.convert("RGBA"),shadow.filter(ImageFilter.GaussianBlur(22))).convert("RGB")
r=rounded(icon,95); img.paste(r,(px,py),r)
d=ImageDraw.Draw(img,"RGBA")
# author pill
av=Image.open(avatar_path).convert("RGB").resize((68,68),Image.LANCZOS)
mask=Image.new("L",(68,68),0); ImageDraw.Draw(mask).ellipse([0,0,67,67],fill=255)
pill_w=68+22+int(d.textlength("程序员端哥",font=font(BOLD,42)))+44
d.rounded_rectangle([x,848,x+pill_w,940],radius=46,outline=(200,200,200),width=2)
img.paste(av,(x+14,860),mask)
d=ImageDraw.Draw(img,"RGBA")
d.text((x+104,868),"程序员端哥",font=font(BOLD,42),fill=BLACK)
d.text((x,972),"专注讲人话的AI知识科普",font=font(REG,38),fill=GRAY)
img.save(out); print(out,img.size)
