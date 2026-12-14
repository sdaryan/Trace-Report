"""Render the public diagram without external fonts, images or input data."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parents[1]/'docs/assets'
NAVY, LIGHT, MINT, GOLD = '#0C2036','#E7F4F7','#53E3C4','#FFC778'


def render(step):
    frame = Image.new('RGB',(780,195), NAVY)
    d = ImageDraw.Draw(frame)
    font = ImageFont.load_default(size=16)
    small = ImageFont.load_default(size=13)
    d.text((26,16),'TRACE / 01    +    Local workbook pipeline',font=font,fill=LIGHT)
    d.line((102,90,678,90),fill='#417487',width=3)
    for i,(label,detail) in enumerate([('INPUT','XLSX + codes'),('VALIDATE','Fields / units'),('GROUP','Lots / paths'),('REPORT','4 sheets')]):
        x = 102+i*192
        color = MINT if i <= step//10 else '#6891A8'
        d.rounded_rectangle((x-76,57,x+76,123),radius=12,fill='#123552',outline=color,width=2)
        d.text((x,79),label,font=font,anchor='mm',fill=color)
        d.text((x,102),detail,font=small,anchor='mm',fill=LIGHT)
    x=26+int(728*min(1,step/36))
    d.line((26,144,754,144),fill='#265270',width=2)
    d.line((26,144,x,144),fill=MINT,width=3)
    d.ellipse((x-5,139,x+5,149),fill=GOLD)
    d.text((26,161),'Optional AI   /   aggregate counts only   /   off by default',fill=GOLD,font=small)
    return frame.quantize(colors=64)


def main():
    OUT.mkdir(exist_ok=True,parents=True)
    frames = [render(i) for i in range(37)]
    frames[0].save(OUT/'schematic-demo.gif',save_all=True,append_images=frames[1:],
                   duration=[80]*36+[1100],loop=0,optimize=True,disposal=1)
    badge=[]
    for color in [MINT,'#33B29A','#248070','#33B29A']:
        im=Image.new('RGB',(113,22),NAVY)
        d=ImageDraw.Draw(im)
        d.ellipse((7,7,15,15),fill=color)
        d.text((21,4),'local pipeline',font=ImageFont.load_default(size=13),fill=LIGHT)
        badge.append(im)
    badge[0].save(OUT/'local.gif',save_all=True,append_images=badge[1:],duration=400,loop=0)


if __name__ == '__main__':
    main()
