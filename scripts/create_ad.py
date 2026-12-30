#!/usr/bin/env python3
import os, math, subprocess, textwrap
from PIL import Image, ImageDraw, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display

W,H=720,1280
OUT="build"
os.makedirs(OUT,exist_ok=True)
FONT="/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf"
BOLD="/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf"
if not os.path.exists(FONT):
    FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    BOLD=FONT

def ar(s):
    try: return get_display(arabic_reshaper.reshape(s))
    except Exception: return s

def font(size,bold=False):
    return ImageFont.truetype(BOLD if bold else FONT,size)

def rr(d,xy,r,fill,outline=None,width=1):
    d.rounded_rectangle(xy,radius=r,fill=fill,outline=outline,width=width)

def draw_center(d,y,text,size,fill="#F5F8FF",bold=False):
    f=font(size,bold); t=ar(text); box=d.textbbox((0,0),t,font=f)
    d.text(((W-(box[2]-box[0]))/2,y),t,font=f,fill=fill, direction="rtl")

scenes=[
 ("معلمي السوداني","بوابتك للتفوق في الطب","منصة تعليمية تجمع مصادر التعلم الطبي في مكان واحد",["رحلتك الطبية تبدأ بخطوة منظمة"]),
 ("الكتب والمراجع الطبية","مكتبتك أقرب إليك","اكتشف الكتب والمراجع التي تدعم دراستك",["كتب طبية","مكتبات ورقية ومصادر تعليمية"]),
 ("ملخصات ومحاضرات","افهم وراجع بذكاء","ملخصات مركزة ومحاضرات مسجلة تعود إليها وقتما تشاء",["مراجعة أسهل","تعلم وفق وقتك"]),
 ("الامتحانات وبنك الأسئلة","اختبر معلوماتك","تدرّب على الأسئلة والامتحانات وراجع ما تعلمته",["تقييم فهمك","استعداد أفضل للامتحانات"]),
 ("المسارات والتخصصات","خطوتك التالية أوضح","مواد السنوات الأساسية والسريرية والتخصصات والزمالات المهنية",["Preclinical و Clinical","التخصصات والزمالات"]),
 ("مجتمع طبي متعاون","لا تتعلم وحدك","منتدى وزميل دراسة وورش وفعاليات وفرص مهنية وتطوعية",["تواصل وتبادل الخبرات","اكتشف فرصاً جديدة"]),
]
colors=[("#0B172B","#123B50"),("#102039","#164A59"),("#111D36","#3A315B"),("#0C2635","#155B65"),("#17213A","#3C365C"),("#0B2630","#18564D")]
for i,(title,sub,desc,items) in enumerate(scenes):
    im=Image.new("RGB",(W,H),(9,18,34)); px=im.load()
    c1=tuple(int(colors[i][0][j:j+2],16) for j in (1,3,5))
    c2=tuple(int(colors[i][1][j:j+2],16) for j in (1,3,5))
    for y in range(H):
        t=y/H
        col=tuple(int(c1[k]*(1-t)+c2[k]*t) for k in range(3))
        for x in range(W): px[x,y]=col
    d=ImageDraw.Draw(im,"RGBA")
    # decorative orbit rings and glowing dots
    for rad in (150,220,290):
        d.ellipse((W//2-rad,170-rad,W//2+rad,170+rad),outline=(120,220,210,35),width=3)
    for n in range(18):
        x=(n*137+53*i)%W; y=(n*211+90*i)%H
        d.ellipse((x,y,x+5,y+5),fill=(160,240,230,100))
    rr(d,(42,60,W-42,H-60),34,(7,16,29,155),(110,190,200,90),2)
    # emblem
    d.ellipse((W//2-74,135,W//2+74,283),fill=(100,225,195,30),outline=(125,240,220,210),width=4)
    draw_center(d,174,"+",76,"#9CF2D9",True)
    draw_center(d,350, title, 43, "#FFFFFF", True)
    draw_center(d,430, sub, 34, "#8FEBD5", True)
    # divider
    d.rounded_rectangle((180,505,540,512),radius=4,fill=(125,230,210,190))
    # description wrapped into RTL lines
    words=desc.split(); lines=[]; cur=""
    for word in words:
        test=(cur+" "+word).strip()
        if len(test)>27 and cur: lines.append(cur); cur=word
        else: cur=test
    if cur: lines.append(cur)
    yy=565
    for line in lines:
        draw_center(d,yy,line,27,"#E1EAF5"); yy+=55
    yy=max(760,yy+35)
    for item in items:
        rr(d,(95,yy,W-95,yy+86),22,(255,255,255,18),(135,225,210,105),2)
        draw_center(d,yy+20,"•  "+item,25,"#BDF7E8",True)
        yy+=112
    draw_center(d,1085,"معلمي السوداني   معاً نحو تعليم أفضل ومستقبل مشرف",18,"#B9CADB")
    im.save(f"{OUT}/scene{i+1}.png",quality=95)

# Render each designed scene with subtle motion using FFmpeg, then join.
parts=[]
for i in range(1,7):
    part=f"{OUT}/part{i}.mp4"; parts.append(part)
    cmd=["ffmpeg","-y","-loop","1","-i",f"{OUT}/scene{i}.png","-t","10",
         "-vf",f"scale=1080:1920:flags=lanczos,zoompan=z='min(zoom+0.00035,1.035)':d=300:s=1080x1920:fps=30,format=yuv420p",
         "-r","30","-c:v","libx264","-preset","slow","-crf","19","-tune","animation",part]
    subprocess.run(cmd,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
with open(f"{OUT}/concat.txt","w") as f:
    for p in parts: f.write(f"file '{os.path.abspath(p)}'\n")
subprocess.run(["ffmpeg","-y","-f","concat","-safe","0","-i",f"{OUT}/concat.txt","-c","copy",f"{OUT}/silent.mp4"],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)

narration=("معلمي السوداني، بوابتك للتفوق في الطب. "
"اكتشف الكتب والمراجع الطبية، وراجع الملخصات المركزة والمحاضرات المسجلة في أي وقت. "
"اختبر معلوماتك عبر الامتحانات وبنك الأسئلة، وتابع مسارك من السنوات الأساسية إلى التدريب السريري. "
"تعرّف على التخصصات الطبية والزمالات والامتحانات المهنية. "
"وانضم إلى مجتمع طبي متعاون عبر المنتدى وزميل الدراسة والورش والفعاليات والفرص المهنية والتطوعية. "
"معلمي السوداني، مصادر تعلمك ومجتمعك الطبي في مكان واحد. ابدأ رحلتك الآن.")
with open(f"{OUT}/narration.txt","w",encoding="utf-8") as f: f.write(narration)
# Voice generation is free to run; if the public TTS endpoint is unavailable, keep a clear instrumental soundtrack.
try:
    subprocess.run(["python","-m","edge_tts","--voice","ar-EG-SalmaNeural","--rate","-8%","--text",narration,"--write-media",f"{OUT}/voice.mp3"],check=True,timeout=180)
except Exception as e:
    print("Arabic TTS unavailable; exporting with music only:",e)

# Generate a gentle instrumental bed from layered tones, fade it out cleanly.
music=f"{OUT}/music.m4a"
subprocess.run(["ffmpeg","-y","-f","lavfi","-i","sine=frequency=110:duration=60",
 "-f","lavfi","-i","sine=frequency=164.81:duration=60",
 "-f","lavfi","-i","sine=frequency=220:duration=60",
 "-filter_complex","[0:a]volume=0.055,lowpass=f=350[a0];[1:a]volume=0.025,lowpass=f=500[a1];[2:a]volume=0.018,lowpass=f=700[a2];[a0][a1][a2]amix=inputs=3:duration=longest,afade=t=in:d=3,afade=t=out:st=55:d=5[a]",
 "-map","[a]","-c:a","aac","-b:a","128k",music],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
inputs=["-i",f"{OUT}/silent.mp4","-i",music]
if os.path.exists(f"{OUT}/voice.mp3"): inputs += ["-i",f"{OUT}/voice.mp3"]
if len(inputs)>4:
    filtergraph="[1:a]volume=0.20[m];[2:a]volume=1.35[v];[m][v]amix=inputs=2:duration=longest:dropout_transition=2[a]"
    audio_map=["-filter_complex",filtergraph,"-map","0:v","-map","[a]"]
else:
    audio_map=["-filter_complex","[1:a]volume=0.24[a]","-map","0:v","-map","[a]"]
subprocess.run(["ffmpeg","-y",*inputs,*audio_map,"-t","60","-c:v","libx264","-preset","slow","-crf","19","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-movflags","+faststart",f"{OUT}/ma3alimi-sudani-ad-60s.mp4"],check=True)
print("Created build/ma3alimi-sudani-ad-60s.mp4")
