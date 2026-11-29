"""Crop high-res deck images from the laptop recording (build/demo_desk, 1440x900 css at 4/3 px)."""
import json, sys
from pathlib import Path
from PIL import Image
R = Path(__file__).resolve().parents[1]; D = R / 'build/demo_desk'; OUT = R / 'build/hd'; OUT.mkdir(exist_ok=True)
m = json.loads((D / 'marks.json').read_text())['marks']; md = dict(m); keys = [k for k, _ in m]
fr, t = [], 0.0; L = (D / 'frames.txt').read_text().splitlines()
for i in range(0, len(L) - 1, 2):
    if L[i].startswith('file') and L[i + 1].startswith('duration'): fr.append((t, L[i].split("'")[1])); t += float(L[i + 1].split()[1])
def at(key, q):
    a = md[key]; b = md[keys[keys.index(key) + 1]]; ts = a + (b - a) * q
    return [p for s, p in fr if s <= ts][-1]
K = 4 / 3
SHOTS = {  # name: (mark, fraction, css box x, y, w, h)
    'trap':   ('trap', 0.35, 785, 40, 520, 530),
    'guess':  ('prove', 0.35, 785, 40, 520, 530),
    'proved': ('prove', 0.9, 785, 40, 520, 530),
    'word':   ('word', 0.35, 300, 330, 800, 570),
    'twin':   ('twin', 0.35, 452, 40, 548, 700),
    'math':   ('math', 0.9, 785, 150, 520, 560),
    'ai':     ('ai', 0.6, 785, 200, 520, 680),
    'kpi':    ('teacher', 0.3, 320, 330, 800, 560),
    'tomorrow': ('tomorrow', 0.35, 320, 60, 800, 700),
    'dict':   ('dict', 0.35, 320, 60, 800, 380),
    'full':   ('evidence', 0.9, 0, 0, 1440, 900),
}
for n, (k, q, x, y, w, h) in SHOTS.items():
    im = Image.open(at(k, q)); im.crop((int(x * K), int(y * K), int((x + w) * K), int((y + h) * K))).save(OUT / f'{n}.png')
print('ok', len(SHOTS))
