"""Laptop demo video: browser window on a 1440x900 laptop screen panning to the action, big animated captions, Fish voiceover, music.
Inputs: build/demo/frames + frames.txt + marks.json (tools/demo_video.py), build/demo2/vo/lNN.mp3, build/demo2/music.mp3
Output: submission/demo_voice.mp4"""
import json, re, subprocess, math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
from playwright.sync_api import sync_playwright

R = Path(__file__).resolve().parents[1]; SRC = R / 'build/demo_desk'; D = R / 'build/demo2'; L = D / 'layers_desk'; L.mkdir(parents=True, exist_ok=True)
W, H, FPS = 1920, 1080, 30
marks = dict(json.loads((SRC / 'marks.json').read_text())['marks'])
dur = lambda f: float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)]))

# source frame index: (start_time, path)
fr, t = [], 0.0
lines = (SRC / 'frames.txt').read_text().splitlines()
for i in range(0, len(lines) - 1, 2):
    if lines[i].startswith('file') and lines[i + 1].startswith('duration'):
        fr.append((t, lines[i].split("'")[1])); t += float(lines[i + 1].split()[1])
SRC_END = t
def src_frame(ts):
    lo, hi = 0, len(fr) - 1
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if fr[mid][0] <= ts: lo = mid
        else: hi = mid - 1
    return fr[lo][1]

# windows on the phone screen (css px, phone 390x844); shown 470 css tall
WIN = {'top': 0, 'mid': 59, 'bot': 118}
SEG = [  # key, source start, source end, window, headline, subline
    ('intro', None, None, None, '', ''),
    ('offline', marks['offline'], marks['evidence'], 'top', 'Работает без интернета', 'открыли сайт один раз — и всё'),
    ('evidence', marks['evidence'], marks['trap'], 'top', 'Сначала доказательство', 'ученик нажимает в тексте, где ответ'),
    ('trap', marks['trap'], marks['prove'], 'bot', 'Объясняет ошибку', 'смотрела время выезда, а нужно — прибытия'),
    ('prove', marks['prove'], marks['word'], 'bot', 'Угадал? Докажи', 'верный ответ без доказательства не засчитан'),
    ('word', marks['word'], marks['twin'], 'bot', 'Перевод в одно касание', 'қазақша ↔ русский, без интернета'),
    ('twin', marks['twin'], marks['math'], 'top', 'Два языка', 'тот же текст, те же ответы'),
    ('math', marks['math'], marks['ai'], 'mid', 'Математика', 'сначала покажи нужные данные'),
    ('ai', marks['ai'], marks['teacher'], 'bot', 'ИИ-помощник', 'наводит, но ответ не выдаёт'),
    ('teacher', marks['teacher'], marks['tomorrow'], 'mid', '24% — угадали', 'верных ответов класса без доказательства'),
    ('tomorrow', marks['tomorrow'], marks['dict'], 'top', 'План на завтра', 'приём на 10 минут для учителя'),
    ('end', marks['dict'], marks['end'], 'top', '', ''),
]
vo = [D / 'vo' / f'l{i:02d}.mp3' for i in range(len(SEG))]
segs, t0 = [], 0.0
for i, s in enumerate(SEG):
    d = dur(vo[i]) + (0.55 if i else 0.9)
    if s[0] == 'end': d += 1.6
    segs.append({'k': s[0], 'a': s[1], 'b': s[2], 'win': s[3], 'h': s[4], 'sub': s[5], 't0': t0, 'd': d, 'vo': vo[i]})
    t0 += d
TOTAL = t0
print('total', round(TOTAL, 1), 's')

# ---- static layers via HTML ----
FONT = '<link href="https://fonts.googleapis.com/css2?family=Unbounded:wght@700;800&family=Inter:wght@500;700;800&display=swap" rel="stylesheet">'
CSS = "body{margin:0;font-family:Inter,sans-serif} .u{font-family:Unbounded,sans-serif;font-weight:800;letter-spacing:-.02em}"
BG = f"""<html><head>{FONT}<style>{CSS}</style></head><body style="width:{W}px;height:{H}px;background:radial-gradient(1200px 900px at 75% 40%,#145a54 0%,#0b3532 55%,#082725 100%)">
<div style="position:absolute;left:96px;top:70px;display:flex;align-items:center;gap:18px"><div class="u" style="width:64px;height:64px;border-radius:16px;background:#f6c445;color:#0b3532;font-size:40px;display:flex;align-items:center;justify-content:center">І</div>
<div class="u" style="color:#fff;font-size:40px">Ізден</div><div style="color:#9fdccf;font-size:22px;font-weight:700;letter-spacing:.12em;margin-left:10px">DEMO · IZDEN.VERCEL.APP</div></div></body></html>"""
def cap_html(i, s):
    n = sum(1 for x in segs if x['h'])
    k = [x for x in segs if x['h']].index(s) + 1
    return f"""<html><head>{FONT}<style>{CSS}</style></head><body style="width:520px;height:600px;background:transparent">
<div style="display:inline-block;background:#f6c445;color:#0b3532;font-weight:800;font-size:26px;padding:6px 16px;border-radius:99px;margin-bottom:26px">{k:02d} / {n:02d}</div>
<div class="u" style="color:#fff;font-size:48px;line-height:1.1;margin-bottom:22px;max-width:500px">{s['h']}</div>
<div style="color:#bfe3dc;font-size:29px;font-weight:600;line-height:1.3">{s['sub']}</div></body></html>"""
INTRO = f"""<html><head>{FONT}<style>{CSS}</style></head><body style="width:{W}px;height:{H}px;background:#0b3532;display:flex;align-items:center;justify-content:center">
<div style="text-align:center;color:#fff"><div class="u" style="font-size:104px;line-height:1.05">Ответ верный.<br>Но он <span style="color:#f6c445">понял</span><br>или <span style="color:#f6c445">угадал</span>?</div></div></body></html>"""
END = f"""<html><head>{FONT}<style>{CSS}</style></head><body style="width:{W}px;height:{H}px;background:#0b3532;display:flex;align-items:center;justify-content:center">
<div style="text-align:center;color:#fff"><div style="display:inline-flex;align-items:center;gap:28px;margin-bottom:40px"><div class="u" style="width:130px;height:130px;border-radius:32px;background:#f6c445;color:#0b3532;font-size:84px;display:flex;align-items:center;justify-content:center">І</div><div class="u" style="font-size:140px">Ізден</div></div>
<div class="u" style="font-size:66px;margin-bottom:30px">Сначала докажи — потом ответь</div><div style="font-size:38px;color:#bfe3dc;font-weight:600">чтение и математика · қазақша и русский · без интернета</div>
<div class="u" style="font-size:52px;color:#f6c445;margin-top:44px">izden.vercel.app</div></div></body></html>"""
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': W, 'height': H})
    for name, html in (('bg', BG), ('intro', INTRO), ('end', END)):
        pg.set_content(html); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(700); pg.screenshot(path=str(L / f'{name}.png'))
    pc = b.new_page(viewport={'width': 520, 'height': 600})
    for i, s in enumerate(segs):
        if s['h']:
            pc.set_content(cap_html(i, s)); pc.evaluate('document.fonts.ready'); pc.wait_for_timeout(400); pc.screenshot(path=str(L / f'cap{i:02d}.png'), omit_background=True)
    b.close()

bg = Image.open(L / 'bg.png').convert('RGB'); intro = Image.open(L / 'intro.png').convert('RGB'); end = Image.open(L / 'end.png').convert('RGB')
caps = {i: Image.open(L / f'cap{i:02d}.png').convert('RGBA') for i, s in enumerate(segs) if s['h']}
# phone card geometry
SVW, SVH, SX0 = 1440, 900, 140; RW = 1160; CW, CH = 1270, 840; VIS_H = RW * CH / CW
BAR = 46; CX, CY = W - CW - 44, (H - CH - BAR) // 2 + BAR + 30
mask = Image.new('L', (CW, CH), 0); ImageDraw.Draw(mask).rounded_rectangle((0, -30, CW - 1, CH - 1), 18, fill=255)
shadow = Image.new('RGBA', (CW + 120, CH + BAR + 120), (0, 0, 0, 0)); ImageDraw.Draw(shadow).rounded_rectangle((60, 80, CW + 60, CH + BAR + 70), 18, fill=(0, 0, 0, 150))
shadow = shadow.filter(ImageFilter.GaussianBlur(30))
base = bg.copy().convert('RGBA'); base.alpha_composite(shadow, (CX - 60, CY - BAR - 60))
d = ImageDraw.Draw(base); d.rounded_rectangle((CX, CY - BAR, CX + CW - 1, CY + 20), 18, fill=(232, 228, 218))
for j, c in enumerate([(237, 106, 94), (245, 191, 79), (98, 197, 84)]): d.ellipse((CX + 22 + j * 26, CY - BAR + 16, CX + 36 + j * 26, CY - BAR + 30), fill=c)
d.rounded_rectangle((CX + 140, CY - BAR + 9, CX + 640, CY - 9), 14, fill=(250, 248, 243))
from PIL import ImageFont
try: fnt = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 19)
except Exception: fnt = ImageFont.load_default()
d.text((CX + 162, CY - BAR + 12), 'izden.vercel.app', fill=(60, 70, 68), font=fnt)
base = base.convert('RGB')
ease = lambda x: 0.5 - 0.5 * math.cos(math.pi * max(0, min(1, x)))
cache = {}
def phone_img(path):
    if path not in cache:
        if len(cache) > 40: cache.clear()
        cache[path] = Image.open(path).convert('RGB')
    return cache[path]

ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                       '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', str(D / 'video_desk.mp4')], stdin=subprocess.PIPE)
N = int(TOTAL * FPS)
prev_win = 0
for n in range(N):
    tt = n / FPS
    si = max(i for i, s in enumerate(segs) if s['t0'] <= tt + 1e-6)
    s = segs[si]; lt = tt - s['t0']
    if s['k'] == 'intro':
        f = intro.copy(); z = 1 + 0.03 * lt / s['d']
        f = f.resize((int(W * z), int(H * z)), Image.BILINEAR).crop(((int(W * z) - W) // 2, (int(H * z) - H) // 2, (int(W * z) - W) // 2 + W, (int(H * z) - H) // 2 + H))
        if lt > s['d'] - 0.3: f = Image.blend(f, base, ease((lt - (s['d'] - 0.3)) / 0.3))
        ff.stdin.write(f.tobytes()); continue
    # source time: map segment to its source range (speed to fit), hold last frame if voice is longer
    span = s['b'] - s['a']; rate = max(0.8, span / s['d'])
    st = min(s['b'] - 0.04, s['a'] + lt * rate)
    img = phone_img(src_frame(st))
    # window y: pan from previous window during first 0.55 s, then slow drift
    py = SEGS_Y = WIN[s['win']]
    pprev = WIN[segs[si - 1]['win']] if si > 1 and segs[si - 1]['win'] else py
    y = pprev + (py - pprev) * ease(lt / 0.55)
    zoom = 1 + 0.035 * ease(lt / s['d'])
    vh = VIS_H / zoom; vw = RW / zoom; x0 = SX0 + (RW - vw) / 2; y0 = max(0, min(SVH - vh, y + (VIS_H - vh) / 2))
    k = img.width / SVW
    crop = img.crop((int(x0 * k), int(y0 * k), int((x0 + vw) * k), int((y0 + vh) * k))).resize((CW, CH), Image.LANCZOS)
    f = base.copy(); f.paste(crop, (CX, CY), mask)
    if s['h']:
        c = caps[si]; a = ease(lt / 0.4); dy = int(50 * (1 - a))
        layer = c.copy(); layer.putalpha(c.getchannel('A').point(lambda v: int(v * a)))
        f = f.convert('RGBA'); f.alpha_composite(layer, (60, 330 + dy)); f = f.convert('RGB')
    # progress bar
    ImageDraw.Draw(f).rectangle((0, H - 8, int(W * tt / TOTAL), H), fill=(246, 196, 69))
    if s['k'] == 'end':
        a = ease((lt - 1.2) / 0.6)
        if a > 0: f = Image.blend(f, end, a)
    ff.stdin.write(f.tobytes())
ff.stdin.close(); ff.wait()

# audio: voice lines at segment starts, music ducked under the voice
inp, flt = [], []
for i, s in enumerate(segs):
    inp += ['-i', str(s['vo'])]
    flt.append(f"[{i}:a]aresample=48000,adelay={int((s['t0'] + (0.35 if i else 0.15)) * 1000)}:all=1[v{i}]")
vi = len(segs)
flt.append(''.join(f'[v{i}]' for i in range(vi)) + f'amix=inputs={vi}:normalize=0,asplit=2[voice][sc]')
inp += ['-i', str(D / 'music.mp3')]
flt.append(f"[{vi}:a]aresample=48000,atrim=0:{TOTAL:.2f},afade=t=in:d=1,afade=t=out:st={TOTAL - 2.5:.2f}:d=2.5,volume=0.55[m0]")
flt.append('[m0][sc]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=350[mduck]')
flt.append(f'[voice][mduck]amix=inputs=2:normalize=0,loudnorm=I=-15:TP=-1.5:LRA=9,atrim=0:{TOTAL:.2f}[a]')
subprocess.run(['ffmpeg', '-y', '-v', 'error', *inp, '-filter_complex', ';'.join(flt), '-map', '[a]', '-c:a', 'aac', '-b:a', '192k', str(D / 'audio_desk.m4a')], check=True)
out = R / 'demo_voice.mp4'
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(D / 'video_desk.mp4'), '-i', str(D / 'audio_desk.m4a'), '-c', 'copy', '-shortest', '-movflags', '+faststart', str(out)], check=True)
print(out, round(out.stat().st_size / 1e6, 1), 'MB', round(TOTAL, 1), 's')
