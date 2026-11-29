"""Mix the Higgsfield voiceover (build/demo/vo/v00..v10.mp3, one line per caption step) into demo.mp4 -> demo_voice.mp4.
Each line starts at its step mark (or right after the previous line); a line that would run far into the next step is sped up a little (max 1.18x)."""
import json, subprocess
from pathlib import Path
R = Path(__file__).resolve().parents[1]; D = R / 'build/demo'; VO = D / 'vo'
M = json.loads((D / 'marks.json').read_text())
keys = ['offline','evidence','trap','prove','word','twin','math','ai','teacher','tomorrow','dict']
mk = dict(M['marks']); total = float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(R/'demo.mp4')]))
dur = lambda f: float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(f)]))
plan, prev_end = [], 0.0
for i, k in enumerate(keys):
    f = VO / f'v{i:02d}.mp3'; d = dur(f)
    start = max(mk[k] + 0.15, prev_end + 0.25)
    nxt = mk[keys[i + 1]] if i + 1 < len(keys) else total - 0.3
    room = nxt + 1.2 - start
    tempo = min(1.18, d / room) if d > room else 1.0
    plan.append((i, round(start, 2), round(tempo, 3), round(d / tempo, 2))); prev_end = start + d / tempo
for p in plan: print('line %d start %.2f tempo %.3f len %.2f' % p)
inp, flt = ['-i', str(R / 'demo.mp4')], []
for n, (i, start, tempo, _) in enumerate(plan):
    inp += ['-i', str(VO / f'v{i:02d}.mp3')]
    flt.append(f'[{n+1}:a]aresample=48000,atempo={tempo},adelay={int(start*1000)}:all=1[a{n}]')
flt.append(''.join(f'[a{n}]' for n in range(len(plan))) + f'amix=inputs={len(plan)}:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11,apad,atrim=0:{total:.2f}[aout]')
out = R / 'demo_voice.mp4'
subprocess.run(['ffmpeg','-y','-v','error',*inp,'-filter_complex',';'.join(flt),'-map','0:v','-map','[aout]','-c:v','copy','-c:a','aac','-b:a','160k','-shortest','-movflags','+faststart',str(out)], check=True)
print(out, round(out.stat().st_size/1e6,1), 'MB, last line ends at', round(prev_end,1), 's of', round(total,1))
