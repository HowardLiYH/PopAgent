#!/usr/bin/env python3
"""Render a 58-second, deterministic vector-style research animation.

Presentation only: Pillow drawing, Kokoro CPU speech and FFmpeg encoding. No learner,
dataset or experimental evaluation is invoked. All research implementations, frozen results and paper PDFs are untouched.
All scene/caption timings derive from individually measured spoken sentences.
"""
import argparse
import hashlib
import json
import math
import platform
import subprocess
import sys
import wave
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, __version__ as PIL_VERSION

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / 'docs/animated-overview'
MEDIA = ROOT / 'assets/financial-risk-control/video'
WORK = Path('/private/tmp/financial-risk-control-animation')
SPEC = json.loads((DOC / 'script.json').read_text())
FPS, WIDTH, HEIGHT, SCALE = 30, 1920, 1080, 1.5
BG = '#f8f7f3'
INK = '#233443'
MUTED = '#5c6b76'
BLUE = '#377caf'
BLUE_LIGHT = '#e4eff8'
ORANGE = '#ba6c24'
ORANGE_LIGHT = '#faead8'
LINE = '#d8dfe2'
WHITE = '#ffffff'
FONT = Path('/System/Library/Fonts/Avenir Next.ttc')


def run(args):
    return subprocess.run([str(a) for a in args], check=True, capture_output=True)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def timestamp(seconds):
    n = round(seconds * 1000)
    h, n = divmod(n, 3600000)
    m, n = divmod(n, 60000)
    s, ms = divmod(n, 1000)
    return f'{h:02}:{m:02}:{s:02}.{ms:03}'


def prepare():
    """Synthesize once and fit scene holds to 58 seconds, without speeding audio."""
    WORK.mkdir(parents=True, exist_ok=True)
    MEDIA.mkdir(parents=True, exist_ok=True)
    speech = []
    rate = 48000
    for i, scene in enumerate(SPEC['scenes']):
        items = []
        for j, sentence in enumerate(scene['sentences']):
            stem = WORK / f'speech-{i}-{j}'
            textfile = stem.with_suffix('.txt')
            wav = stem.with_suffix('.wav')
            key = json.dumps({'text': sentence, 'engine': SPEC['engine'],
                              'revision': SPEC['model_revision'], 'voice': SPEC['voice'], 'speed': SPEC['speed']}, sort_keys=True)
            cache = stem.with_suffix('.key')
            if not wav.exists() or not cache.exists() or cache.read_text() != key:
                from kokoro_narration import synthesize
                textfile.write_text(sentence)
                source = stem.with_suffix('.kokoro.wav')
                synthesize(sentence, source, SPEC['speed'])
                run(['ffmpeg', '-v', 'error', '-y', '-i', source, '-ar', rate, '-ac', 1, '-c:a', 'pcm_s16le', wav])
                cache.write_text(key)
            with wave.open(str(wav)) as w:
                frames = w.readframes(w.getnframes())
            # Trim only long digital-silence tails; retain 120 ms after speech.
            import array
            samples = array.array('h', frames)
            occupied = [k for k, value in enumerate(samples) if abs(value) > 45]
            end = min(len(samples), occupied[-1] + int(.12 * rate)) if occupied else len(samples)
            frames = samples[:end].tobytes()
            items.append((sentence, frames, len(frames) / 2 / rate))
        speech.append(items)
    duration = SPEC['duration_seconds']
    base = sum(item[2] for scene in speech for item in scene)
    # A brief breathing gap between sentences and room for visual scene transitions.
    mandatory = base + .18 * (sum(map(len, speech)) - len(speech)) + .45 * len(speech)
    if mandatory > duration - .6:
        raise RuntimeError(f'Speech needs {mandatory:.2f}s; revise the script, do not silently speed it up.')
    hold = (duration - mandatory) / len(speech)
    track = bytearray()
    cues, timeline = [], []

    def silence(seconds):
        track.extend(b'\x00\x00' * round(seconds * rate))

    for i, (scene, items) in enumerate(zip(SPEC['scenes'], speech)):
        start = len(track) / 2 / rate
        silence(.3)
        for j, (sentence, frames, length) in enumerate(items):
            begin = len(track) / 2 / rate
            track.extend(frames)
            finish = len(track) / 2 / rate
            # Each full-sentence cue matches its separately measured audio.
            # Layout wraps long captions without guessing word-level timestamps.
            cues.append({'start': begin, 'end': finish, 'text': sentence, 'scene': scene['id']})
            if j + 1 < len(items):
                silence(.18)
        silence(.15 + hold)
        timeline.append({'id': scene['id'], 'title': scene['title'], 'start': start,
                         'end': len(track) / 2 / rate,
                         'sentences': [s for s, _, _ in items]})
    target_frames = duration * rate
    track = track[:target_frames * 2]
    track.extend(b'\x00' * (target_frames * 2 - len(track)))
    timeline[-1]['end'] = duration
    with wave.open(str(WORK / 'narration-raw.wav'), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(track)
    run(['ffmpeg', '-v', 'error', '-y', '-i', WORK / 'narration-raw.wav',
         '-af', 'loudnorm=I=-16:TP=-1.5:LRA=7', '-ar', rate, WORK / 'narration.wav'])
    data = {'duration_seconds': duration, 'fps': FPS, 'speech_seconds': base,
            'caption_timing': 'Exact measured sentence-audio boundaries; full-sentence cues.',
            'scenes': timeline, 'cues': cues}
    (DOC / 'timeline.json').write_text(json.dumps(data, indent=2) + '\n')
    vtt = ['WEBVTT', '']
    for i, cue in enumerate(cues, 1):
        vtt += [str(i), f"{timestamp(cue['start'])} --> {timestamp(cue['end'])}", cue['text'], '']
    (MEDIA / 'animation-en.vtt').write_text('\n'.join(vtt))
    md = ['# Financial Risk and Control — animated overview', '',
          '**Yuhao Li · 58 seconds · 4 December 2026**', '',
          'Synthetic narration (Kokoro Michael), not a recording of the author’s voice.', '']
    for s in timeline:
        md += [f"## {timestamp(s['start'])[:8]} — {s['title']}", '', ' '.join(s['sentences']), '']
    md += ['## Evidence and interpretation', '',
           '- The model mixes bounded log-variance corrections; it is not an arithmetic average of variance forecasts. Gate weights in the animation are illustrative.',
           '- The 364-date fixed-basket diagnostic and 365-day inverse-volatility account replay are separate evaluations of reused 2025 BTC/ETH/SOL evidence.',
           '- The primary paired interval spans zero: neither superiority nor equivalence is established. Pooled HAR’s ranking is descriptive.',
           '- All twelve risky replays lose money under the declared execution assumptions. This does not identify a cause or predict future returns.',
           '- Forecast-scale caps did not bind in the sample. No claim of algorithmic novelty, profitable trading or deployment readiness is made.', '',
           '[Read the paper](../../../docs/v2/paper_completion/paper.pdf) · [Evidence and build instructions](../../../docs/animated-overview/README.md)', '']
    (MEDIA / 'animation-transcript.md').write_text('\n'.join(md))
    print(json.dumps({'speech_seconds': base, 'duration_seconds': duration,
                      'scene_lengths': {s['id']: round(s['end']-s['start'], 2) for s in timeline}}, indent=2))
    return data


@lru_cache(None)
def font(size, bold=False):
    return ImageFont.truetype(str(FONT), round(size * SCALE), index=2 if bold else 7)


def ease(value):
    x = max(0, min(1, value))
    return x * x * (3 - 2 * x)


def mix(a, b, t):
    return a + (b - a) * t


def rgb(c):
    return tuple(int(c[k:k+2], 16) for k in (1, 3, 5))


def blend(a, b, p):
    return tuple(round(mix(x, y, p)) for x, y in zip(rgb(a), rgb(b)))


class Canvas:
    def __init__(self):
        self.image = Image.new('RGB', (round(1280*SCALE), round(720*SCALE)), BG)
        self.d = ImageDraw.Draw(self.image)

    def text(self, x, y, text, size=24, color=INK, bold=False, anchor='lt'):
        self.d.text((round(x*SCALE), round(y*SCALE)), text, font=font(size, bold), fill=color, anchor=anchor)

    def line(self, points, fill=LINE, width=2):
        self.d.line([(round(x*SCALE), round(y*SCALE)) for x,y in points], fill=fill, width=max(1,round(width*SCALE)), joint='curve')

    def rect(self, x,y,w,h, fill=WHITE, outline=None, radius=14, width=1):
        self.d.rounded_rectangle((round(x*SCALE),round(y*SCALE),round((x+w)*SCALE),round((y+h)*SCALE)),
                                radius=round(radius*SCALE), fill=fill, outline=outline, width=max(1,round(width*SCALE)))

    def circle(self,x,y,r,fill=WHITE,outline=None,width=1):
        self.d.ellipse(((x-r)*SCALE,(y-r)*SCALE,(x+r)*SCALE,(y+r)*SCALE),fill=fill,outline=outline,width=round(width*SCALE))

    def card(self,x,y,w,h,fill=WHITE,outline=LINE):
        self.rect(x+2,y+5,w,h,fill='#ebece8',radius=16)
        self.rect(x,y,w,h,fill=fill,outline=outline,radius=16)

    def arrow(self,a,b,color=BLUE,progress=1,dot=None,width=2):
        p = ease(progress)
        end = (mix(a[0],b[0],p),mix(a[1],b[1],p))
        self.line([a,end],color,width)
        theta = math.atan2(b[1]-a[1],b[0]-a[0])
        if p > .08:
            for sign in (-1,1):
                self.line([end,(end[0]-9*math.cos(theta+sign*.45),end[1]-9*math.sin(theta+sign*.45))],color,width)
        if dot is not None and p > .95:
            q = dot % 1
            self.circle(mix(a[0],b[0],q),mix(a[1],b[1],q),5,color)

    def network(self,x,y,w=98,h=48,active=0,color=BLUE,phase=0,radius=4.5):
        xs=[x,x+w/2,x+w]
        ys=[y,y+h/2,y+h]
        for k in range(2):
            for a in ys:
                for b in ys:
                    self.line([(xs[k],a),(xs[k+1],b)],blend(LINE,color,.3*active),.8)
        for k,xx in enumerate(xs):
            for j,yy in enumerate(ys):
                pulse=.7+.3*math.sin(phase*4-k*.7+j*.2)
                self.circle(xx,yy,radius,blend(WHITE,color,active*pulse),color if active>.1 else '#9faeb8',1)

    def module(self,x,y,n,active=0,color=BLUE,w=160,h=112,phase=0):
        light=BLUE_LIGHT if color==BLUE else ORANGE_LIGHT
        self.card(x,y,w,h,blend(WHITE,light,active),blend(LINE,color,active*.65))
        if h < 100:
            self.text(x+15,y+27,f'Expert {n}',17,INK,True)
            self.network(x+106,y+21,w-122,h-42,active,color,phase,radius=3)
        else:
            self.text(x+16,y+12,f'Expert {n}',18,INK,True)
            self.network(x+32,y+47,w-64,h-63,active,color,phase)

    def pill(self,x,y,text,color=BLUE,fill=BLUE_LIGHT,size=17):
        width=self.d.textlength(text,font=font(size,True))/SCALE+30
        self.rect(x,y,width,32,fill,radius=16)
        self.text(x+15,y+7,text,size,color,True)
        return width


def header(c,number,title,tag):
    c.circle(69,55,15,INK)
    c.text(69,54,str(number),15,WHITE,True,'mm')
    c.text(94,43,tag,16,MUTED,True)
    c.text(64,91,title,41,INK,True)


def question(c,u,p,t):
    c.text(640,72,'FINANCIAL RISK AND CONTROL',18,MUTED,True,'mt')
    c.text(640,128,'Better risk forecasts.',48,INK,True,'mt')
    c.text(640,189,'Better portfolio decisions?',48,INK,True,'mt')
    for i,(title,subtitle,color,light) in enumerate([
        ('Forecast','Estimate tomorrow’s risk',BLUE,BLUE_LIGHT),
        ('Decide','Choose an exposure',ORANGE,ORANGE_LIGHT),
        ('Evaluate','Follow the account',INK,'#e8edee')]):
        x=105+i*370
        y=mix(344,320,ease((u-i*.22)/.9))
        c.card(x,y,330,156,light,color)
        c.text(x+165,y+30,title,33,color,True,'mt')
        c.text(x+165,y+94,subtitle,20,MUTED,False,'mt')
        if i<2:c.arrow((x+336,y+75),(x+363,y+75),color,dot=t*.45)
    c.text(640,527,'An animated introduction to the completed technical report',21,MUTED,False,'mt')


def architecture(c,u,p,t):
    header(c,1,'Shared knowledge, specialist corrections.','THE MODEL · SCHEMATIC')
    c.card(65,218,265,108,BLUE_LIGHT,BLUE)
    c.text(197,242,'Shared HAR',27,BLUE,True,'mt')
    c.text(197,283,'Base log-variance forecast',18,MUTED,False,'mt')
    c.card(65,399,265,105,ORANGE_LIGHT,ORANGE)
    c.text(197,420,'Learned router',25,ORANGE,True,'mt')
    c.text(197,460,'Context sets mixture weights',17,MUTED,False,'mt')
    for i in range(3):
        y=204+i*110
        c.card(450,y,218,83,WHITE,BLUE)
        c.text(559,y+13,f'Residual expert {i+1}',21,BLUE,True,'mt')
        c.text(559,y+47,'Bounded correction',17,MUTED,False,'mt')
        # Moving dots and changing line emphasis are illustrative, not measured gates.
        weight=.4+.25*math.sin(t*.9+i*2.1)
        c.arrow((330,451),(443,y+42),ORANGE,ease(u/1.1),dot=t*.4+i*.24,width=1+weight*2)
        c.arrow((675,y+42),(801,366),BLUE,ease((u-.3)/1.1),dot=t*.35+i*.2)
    c.text(862,414,'Weighted sum',18,MUTED,False,'mt')
    c.line([(330,260),(377,260),(377,170),(885,170),(885,231)],BLUE,2)
    c.arrow((885,231),(885,246),BLUE,ease(u/.9),dot=t*.35)
    c.text(756,181,'shared base',16,BLUE,False,'mt')
    c.arrow((808,366),(870,306),BLUE,ease((u-.5)/1))
    c.circle(885,278,28,INK)
    c.text(885,275,'+',34,WHITE,True,'mm')
    c.arrow((918,278),(958,278),INK,dot=t*.4)
    c.card(965,220,250,127,BLUE_LIGHT,BLUE)
    c.text(1090,243,'Positive variance',23,BLUE,True,'mt')
    c.text(1090,281,'forecast',25,BLUE,True,'mt')
    c.text(1090,319,'exponentiate + bound',15,MUTED,False,'mt')
    c.text(640,541,'HAR = heterogeneous autoregression · Soft weights mix log-variance corrections',19,MUTED,False,'mt')


def evaluations(c,u,p,t):
    header(c,2,'One forecast set. Two separate evaluations.','THE STUDY · FROZEN 2025 EVIDENCE')
    for i,name in enumerate(('BTC','ETH','SOL')):
        x=87+i*100
        c.circle(x+35,234,32,BLUE_LIGHT,BLUE)
        c.text(x+35,234,name,18,BLUE,True,'mm')
    c.card(74,302,320,135,BLUE_LIGHT,BLUE)
    c.text(234,325,'Common covariance',25,BLUE,True,'mt')
    c.text(234,373,'Same causal correlation',19,MUTED,False,'mt')
    c.text(234,403,'Six frozen forecast families',18,MUTED,False,'mt')
    c.arrow((234,270),(234,296),BLUE,dot=t*.4)
    for j,(title,sub1,sub2,color,light) in enumerate([
        ('Fixed-basket diagnostic','Equal BTC / ETH / SOL direction','Change risk scale · 364 paired dates',BLUE,BLUE_LIGHT),
        ('Simulated account replay','Inverse-volatility allocation','Later fills, marks, fees + funding',ORANGE,ORANGE_LIGHT)]):
        y=203+j*188
        c.arrow((402,368),(573,y+66),color,ease((u-j*.3)/1.2),dot=t*.32+j*.5)
        c.card(580,y,625,151,light,color)
        c.text(610,y+20,title,29,color,True)
        c.text(610,y+70,sub1,21,INK)
        c.text(610,y+107,sub2,20,MUTED)
    c.text(234,500,'Reused development evidence',18,MUTED,False,'mt')


def evidence(c,u,p,t):
    header(c,3,'The routing increment remains inconclusive.','THE PRIMARY RESULT · 364 PAIRED DATES')
    primary=json.loads((ROOT/'artifacts/v2/pc-control-001/diagnostic_summary.json').read_text())['primary']
    lo,hi=primary['intervals']['14']['interval']
    effect=primary['difference']
    def xpos(v):return 145+(v+.004)/.007*990
    c.text(640,180,'Learned routing − direct context · excess risk-target loss',24,INK,True,'mt')
    c.line([(145,334),(1135,334)],LINE,2)
    zero=xpos(0)
    for y in range(239,378,14):c.line([(zero,y),(zero,y+7)],MUTED,1)
    for v in (-.004,-.002,0,.002):
        x=xpos(v);c.line([(x,327),(x,341)],MUTED,1)
        c.text(x,353,'0' if v==0 else f'{v:+.3f}',18,MUTED,False,'mt')
    reveal=ease(u/1.7)
    left=mix(xpos(effect),xpos(lo),reveal);right=mix(xpos(effect),xpos(hi),reveal)
    c.line([(left,290),(right,290)],BLUE,6)
    c.line([(left,277),(left,303)],BLUE,3);c.line([(right,277),(right,303)],BLUE,3)
    c.circle(xpos(effect),290,9,ORANGE)
    c.text(xpos(effect),224,f'{effect:+.6f}'.replace('-','−'),32,ORANGE,True,'mt')
    c.text(640,403,f'Paired 95% interval: [{lo:+.6f}, {hi:+.6f}]'.replace('-','−'),24,INK,True,'mt')
    c.text(640,444,'Interval crosses zero · Neither superiority nor equivalence established',21,MUTED,False,'mt')
    c.pill(270,497,'Pooled HAR: lowest risk-target point loss',BLUE,BLUE_LIGHT,23)
    c.text(640,546,'Descriptive model ranking · 14-day calendar-block interval · Caps did not bind',18,MUTED,False,'mt')


def accounts(c,u,p,t):
    header(c,4,'Account outcomes are a separate test.','THE REPLAY · SIX MODELS × TWO COST SETTINGS')
    c.text(211,230,'12 / 12',68,ORANGE,True,'mt')
    c.text(211,324,'risky paths lost money',23,INK,True,'mt')
    c.text(211,370,'10,000 USDT start',22,MUTED,False,'mt')
    c.text(211,410,'365 days · 2025',20,MUTED,False,'mt')
    c.text(211,451,'Under declared assumptions',17,MUTED,False,'mt')
    rows=json.loads((ROOT/'artifacts/v2/pc-control-001/operational.json').read_text())
    def xp(v):return 760+(v-9600)/400*420
    labels=[('B0','EWMA'),('B1','Local HAR'),('B2','Pooled HAR'),('B4','Direct context'),('B5','Uniform experts'),('MR-S','Learned routing')]
    c.text(970,180,'Final equity (USDT)',22,INK,True,'mt')
    for tick in (9600,9800,10000):
        x=xp(tick);c.line([(x,223),(x,500)],LINE,1)
        c.text(x,510,f'{tick:,}',17,MUTED,False,'mt')
    for i,(key,label) in enumerate(labels):
        y=240+i*47
        c.text(713,y,label,20,INK,key=='MR-S','rm')
        for cost,color in ((1,BLUE),(2,ORANGE)):
            val=next(r['final_equity'] for r in rows if r['model']==key and r['cost_multiplier']==cost)
            # Reveal endpoints without inventing an equity time series.
            q=ease((u-i*.13)/1.0)
            radius=6*q
            c.circle(xp(val),y+(-6 if cost==1 else 6),radius,color)
    c.circle(834,554,5,BLUE);c.text(848,554,'Base costs',17,MUTED,False,'lm')
    c.circle(1003,554,5,ORANGE);c.text(1017,554,'Stress costs',17,MUTED,False,'lm')


def lesson(c,u,p,t):
    header(c,5,'Follow the complete chain.','THE TAKEAWAY · READ THE PAPER FOR THE FULL EVIDENCE')
    for i,(label,sub,color,light) in enumerate([
        ('Forecasts','How accurate is the risk estimate?',BLUE,BLUE_LIGHT),
        ('Decisions','Does the exposure meet its target?',ORANGE,ORANGE_LIGHT),
        ('Accounts','What happens after execution?',INK,'#e8edee')]):
        x=75+i*390;y=mix(281,240,ease((u-i*.2)/.8))
        c.card(x,y,350,178,light,color)
        c.text(x+175,y+37,label,33,color,True,'mt')
        c.text(x+175,y+111,sub,18,MUTED,False,'mt')
        if i<2:c.arrow((x+357,y+89),(x+383,y+89),color,dot=t*.4)
    c.text(640,468,'Better prediction alone does not establish financial value.',27,INK,True,'mt')
    c.text(640,519,'Yuhao Li · github.com/HowardLiYH/financial-risk-control',20,MUTED,False,'mt')
    c.text(640,554,'Completed empirical study · Author-review technical report',18,MUTED,False,'mt')


DRAW={'question':question,'architecture':architecture,'evaluations':evaluations,
      'evidence':evidence,'accounts':accounts,'lesson':lesson}

def render_frame(t,data,captions=False):
    s=next((s for s in data['scenes'] if s['start']<=t<s['end']),data['scenes'][-1])
    u=t-s['start']; length=s['end']-s['start']; p=u/length
    c=Canvas()
    DRAW[s['id']](c,u,p,t)
    # Soft transitions apply to the illustration, while the footer stays stable.
    fade=min(1 if s['id']=='question' else ease(u/.24), ease((length-u)/.24))
    if fade<1:c.image=Image.blend(Image.new('RGB',c.image.size,BG),c.image,fade);c.d=ImageDraw.Draw(c.image)
    if captions:
        cue=next((q for q in data['cues'] if q['start']<=t<q['end']),None)
        if cue:
            text=cue['text']
            words=text.split(); lines=['']
            for word in words:
                candidate=(lines[-1]+' '+word).strip()
                if c.d.textlength(candidate,font=font(24))/SCALE>1090:
                    lines.append(word)
                else:lines[-1]=candidate
            if len(lines)>2:raise ValueError('Caption exceeds two lines: '+text)
            width=max(c.d.textlength(line,font=font(24))/SCALE for line in lines)
            y=590 if len(lines)==2 else 607
            c.rect((1280-width-44)/2,y,width+44,76 if len(lines)==2 else 50,INK,radius=10)
            for k,line in enumerate(lines):c.text(640,y+11+31*k,line,24,WHITE,False,'mt')
    c.line([(64,677),(1216,677)],LINE,1)
    c.line([(64,677),(64+1152*t/data['duration_seconds'],677)],BLUE,2)
    c.text(64,692,'FINANCIAL RISK AND CONTROL  /  YUHAO LI',12,MUTED,True)
    c.text(1216,692,'58s  ·  SYNTHETIC NARRATION',12,MUTED,False,'rt')
    return c.image.resize((WIDTH,HEIGHT),Image.Resampling.LANCZOS)


def preview(data):
    frames=[]
    for s in data['scenes']:
        for fraction in (.3,.75):
            t=s['start']+(s['end']-s['start'])*fraction
            path=WORK/f"preview-{s['id']}-{int(fraction*100)}.png"
            im=render_frame(t,data,True); im.save(path)
            thumb=im.resize((640,360),Image.Resampling.LANCZOS)
            frames.append(thumb)
    sheet=Image.new('RGB',(1280,360*6),BG)
    for i,im in enumerate(frames):sheet.paste(im,((i%2)*640,(i//2)*360))
    sheet.save(WORK/'contact-sheet.png')
    # Poster is a designed still from the opening, with an explicit play affordance.
    c=Canvas(); question(c,3,.7,3)
    c.pill(477,582,'WATCH THE 58-SECOND EXPLAINER',BLUE,BLUE_LIGHT,16)
    c.image.resize((WIDTH,HEIGHT),Image.Resampling.LANCZOS).save(MEDIA/'animation-poster.png')
    print('Previews:',WORK/'contact-sheet.png')


def encode(data,captions=False):
    suffix='-captioned' if captions else ''
    path=MEDIA/f'financial-risk-control-animation{suffix}.mp4'
    args=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-vcodec','rawvideo','-pix_fmt','rgb24',
          '-s',f'{WIDTH}x{HEIGHT}','-r',str(FPS),'-i','-','-i',str(WORK/'narration.wav'),'-map','0:v','-map','1:a',
          '-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k',
          '-t',str(data['duration_seconds']),'-movflags','+faststart','-metadata','title=Financial Risk and Control — from forecasts to decisions',
          '-metadata','artist=Yuhao Li',str(path)]
    log=WORK/f'encode{suffix}.log'
    with log.open('wb') as stderr:
        process=subprocess.Popen(args,stdin=subprocess.PIPE,stderr=stderr)
        try:
            for frame in range(round(data['duration_seconds']*FPS)):
                process.stdin.write(render_frame(frame/FPS,data,captions).tobytes())
                if frame%(FPS*10)==0:print(f'{path.name}: {frame/FPS:.0f}s',flush=True)
        finally:
            process.stdin.close()
        if process.wait():raise RuntimeError(log.read_text())
    print('Rendered',path.name,path.stat().st_size,flush=True)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--prepare',action='store_true')
    parser.add_argument('--preview',action='store_true')
    parser.add_argument('--render',choices=['clean','captioned','both'])
    args=parser.parse_args()
    data=prepare() if args.prepare else json.loads((DOC/'timeline.json').read_text())
    if args.preview:preview(data)
    if args.render:
        for captions in ([False,True] if args.render=='both' else [args.render=='captioned']):encode(data,captions)
        provenance={'python':sys.version,'platform':platform.platform(),'pillow':PIL_VERSION,
                    'ffmpeg':run(['ffmpeg','-version']).stdout.decode().splitlines()[0],
                    'font_path':str(FONT),'font_sha256':sha(FONT),'voice':SPEC['voice'],
                    'voice_speed':SPEC['speed'], 'engine':SPEC['engine'], 'model_revision':SPEC['model_revision'],'narration_sha256':sha(WORK/'narration.wav'),
                    'script_sha256':sha(DOC/'script.json'),'narration_helper_sha256':sha(ROOT/'tools/publication/kokoro_narration.py'),'builder_sha256':sha(Path(__file__)),
                    'render':{'width':WIDTH,'height':HEIGHT,'fps':FPS,'seconds':data['duration_seconds']},
                    'note':'Visual rendering is deterministic; system voice/encoder versions may affect byte-for-byte rebuilds.'}
        (DOC/'build.json').write_text(json.dumps(provenance,indent=2)+'\n')


if __name__=='__main__':main()
