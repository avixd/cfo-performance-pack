"""Build the narrated walkthrough video from frames recorded in the Power BI service (1280x720, 30 fps).

The frames in docs/video/service-frames are browser captures of the published report before and after each click (canvas only, no
account or tenant name, the viewer greeting blanked). The camera, the cursor and the click ripple are drawn between them; every
number on screen is what the service showed. The storyboard is docs/video/service-frames/storyboard.json, so the text and the
timing can change without touching this file.

Voice: Kokoro-82M (Apache 2.0) through the `kokoro-onnx` package. Download the two model files once from
https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0 (kokoro-v1.0.int8.onnx, voices-v1.0.bin)
and pass their folder:   python -I scripts/build_video.py <model-folder> <output.mp4>
Add  --stills <folder>  to write one still per sentence instead of the video (check these first; they take seconds).
Needs ffmpeg, OpenCV, Pillow, numpy, soundfile and kokoro-onnx. Captions sit under the report, never on it; an .srt is written too.
"""
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FRAMES = ROOT / 'docs' / 'video' / 'service-frames'
W, H, FPS = 1280, 720, 30
STAGE_H = 640                    # the report is shown above this line, captions below it
NAVY, ACCENT, SOFT, STRIP = (31, 58, 95), (127, 176, 230), (190, 200, 215), (20, 28, 40)
FONT = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
FONT_REG = '/usr/share/fonts/opentype/inter/Inter-Regular.otf'
GAP, TAIL = 0.35, 0.6            # silence between sentences; hold at the end of a scene
MOVE = 0.9                       # seconds for a camera move


def font(size, bold=True):
    return ImageFont.truetype(FONT if bold else FONT_REG, size)


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def card(kind):
    """Title, method and closing cards (RGB array, full frame)."""
    im = Image.new('RGB', (W, H), NAVY)
    d = ImageDraw.Draw(im)
    if kind == 'title':
        d.text((90, 250), 'CFO Performance Pack', font=font(64), fill='white')
        d.text((92, 340), 'Did we really beat budget?', font=font(32, False), fill=ACCENT)
        d.text((92, 470), 'Recorded in the Power BI service', font=font(22, False), fill=SOFT)
        d.text((92, 502), 'Fictional company · Microsoft AdventureWorksDW sample data', font=font(22, False), fill=SOFT)
    elif kind == 'code':
        d.text((90, 96), 'Why the numbers can be trusted', font=font(46), fill='white')
        rows = [('335 / 335', 'values match an independent pandas recalculation, within $1'),
                ('509', 'DAX measures and 14 shared functions, reviewable as text'),
                ('13', 'report pages generated from Python'),
                ('CI', 'tests, best-practice rules and a byte-for-byte data rebuild on every push')]
        for i, (k, v) in enumerate(rows):
            y = 210 + i * 82
            d.text((90, y), k, font=font(36), fill=ACCENT)
            d.text((310, y + 7), v, font=font(25, False), fill='white')
    elif kind == 'close':
        d.text((90, 250), 'Fictional data. Real method.', font=font(56), fill='white')
        d.text((92, 345), 'github.com/avixd/cfo-performance-pack', font=font(32, False), fill=ACCENT)
        d.text((92, 395), 'avixd.github.io', font=font(24, False), fill=SOFT)
    return np.asarray(im)


def caption_strip(text):
    im = Image.new('RGB', (W, H - STAGE_H), STRIP)
    d = ImageDraw.Draw(im)
    f, lines, cur = font(25), [], ''
    for wd in text.split():
        trial = (cur + ' ' + wd).strip()
        if d.textlength(trial, font=f) > W - 120:
            lines.append(cur)
            cur = wd
        else:
            cur = trial
    lines.append(cur)
    if len(lines) > 2:
        raise SystemExit(f'caption needs {len(lines)} lines: {text}')
    lh, top = 32, (H - STAGE_H - 32 * len(lines)) / 2 - 1
    for i, ln in enumerate(lines):
        d.text(((W - d.textlength(ln, font=f)) / 2, top + i * lh), ln, font=f, fill='white')
    return np.asarray(im)


def cursor_sprite(size=34):
    """Arrow pointer, RGBA, hot spot at (4, 3) after scaling."""
    s = 8
    im = Image.new('RGBA', (size * s, size * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = [(4, 3), (4, 25), (9.5, 20), (13, 28), (17, 26.2), (13.6, 18.6), (21, 18.2)]
    d.polygon([(x * s, y * s) for x, y in pts], fill='white', outline=(25, 25, 25), width=int(1.6 * s))
    return np.asarray(im.resize((size, size), Image.LANCZOS))


def blend(dst, sprite, x, y):
    h, w = sprite.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(dst.shape[1], x + w), min(dst.shape[0], y + h)
    if x0 >= x1 or y0 >= y1:
        return
    sp = sprite[y0 - y:y1 - y, x0 - x:x1 - x]
    a = sp[..., 3:4].astype(np.uint16)
    roi = dst[y0:y1, x0:x1]
    roi[:] = ((sp[..., :3].astype(np.uint16) * a + roi.astype(np.uint16) * (255 - a)) // 255).astype(np.uint8)


class Stage:
    """Draws the report region: camera view (cx, cy, w) in capture pixels, 'full' = the whole page."""

    def __init__(self, frames):
        self.img = {}
        self.dir = frames

    def load(self, name):
        if name not in self.img:
            im = cv2.imread(str(self.dir / name))
            if im is None:
                raise SystemExit(f'missing frame {name}')
            self.img[name] = cv2.cvtColor(im, cv2.COLOR_BGR2RGB)
        return self.img[name]

    def full(self, name):
        h, w = self.load(name).shape[:2]
        return (w / 2, h / 2, max(w, h * W / STAGE_H))

    def draw(self, name, view):
        im = self.load(name)
        cx, cy, vw = view
        k = W / vw
        m = np.float32([[k, 0, W / 2 - k * cx], [0, k, STAGE_H / 2 - k * cy]])
        return cv2.warpAffine(im, m, (W, STAGE_H), flags=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=STRIP)


def clamp(view, shape):
    """Keep the view inside the capture unless it is the full page."""
    h, w = shape[:2]
    cx, cy, vw = view
    vh = vw * STAGE_H / W
    cx = w / 2 if vw >= w else min(max(cx, vw / 2), w - vw / 2)
    cy = h / 2 if vh >= h else min(max(cy, vh / 2), h - vh / 2)
    return (cx, cy, vw)


def build_timeline(story, stage, seconds):
    """One entry per sentence: start, end, image before, image after, click point and time, camera from/to."""
    out, t, scene_view, cur, pointer = [], 0.0, None, None, None
    for si, sc in enumerate(story['scenes']):
        for li, ln in enumerate(sc['lines']):
            dur = seconds[(si, li)] + (GAP if li + 1 < len(sc['lines']) else TAIL)
            e = {'scene': si, 'line': li, 't0': t, 't1': t + dur, 'say_end': t + seconds[(si, li)], 'caption': ln['caption'], 'card': sc.get('card')}
            if not sc.get('card'):
                before = ln.get('image') or cur
                view = clamp(tuple(ln['view']), stage.load(before).shape) if ln.get('view') else stage.full(before)
                e.update(before=before, after=ln.get('after'), click=ln.get('click'), at=ln.get('at', 0.45), v0=scene_view or stage.full(before), v1=view, p0=pointer)
                if ln.get('click'):
                    pointer = tuple(ln['click'])
                scene_view, cur = view, e['after'] or before
            else:
                scene_view, pointer = None, None
            out.append(e)
            t += dur
    return out, t


def render(e, ts, stage, strips, cards, sprite):
    u, dur = ts - e['t0'], e['t1'] - e['t0']
    if e['card']:
        fr = cards[e['card']].copy()
        return fr
    a = ease(u / MOVE)
    v = tuple(x + (y - x) * a for x, y in zip(e['v0'], e['v1']))
    click_t = e['at'] * dur if e['click'] else None
    name = e['before']
    st = stage.draw(name, v)
    if e['after'] and click_t is not None and u >= click_t + 0.12:
        f = ease((u - click_t - 0.12) / 0.3)
        new = stage.draw(e['after'], v)
        st = new if f >= 1 else cv2.addWeighted(new, f, st, 1 - f, 0)
    if e['click']:
        k = W / v[2]
        to = lambda p: (W / 2 + (p[0] - v[0]) * k, STAGE_H / 2 + (p[1] - v[1]) * k)
        tx, ty = to(e['click'])
        fx, fy = to(e['p0']) if e['p0'] else (tx + 260, ty + 200)
        m = ease((u - max(0.0, click_t - 0.9)) / 0.8)
        px, py = fx + (tx - fx) * m, fy + (ty - fy) * m
        since = u - click_t
        if 0 <= since < 0.45:
            r = int(8 + 34 * since / 0.45)
            ov = st.copy()
            cv2.circle(ov, (int(tx), int(ty)), r, (240, 160, 40), 3, cv2.LINE_AA)
            st = cv2.addWeighted(ov, 1 - since / 0.45, st, since / 0.45, 0)
        blend(st, sprite, int(px) - 4, int(py) - 3)
    return np.vstack([st, strips[e['caption']]])


def main(model_dir, out, stills=None):
    import soundfile as sf
    from kokoro_onnx import Kokoro
    story = json.loads((FRAMES / 'storyboard.json').read_text())
    tts = Kokoro(str(Path(model_dir) / 'kokoro-v1.0.int8.onnx'), str(Path(model_dir) / 'voices-v1.0.bin'))

    def speak(text, speed):
        """Speech is slow to generate and never changes for the same sentence, so keep it next to the model files."""
        kept = Path(model_dir) / 'speech' / (hashlib.sha256(f'{speed}|{text}'.encode()).hexdigest()[:16] + '.wav')
        if not kept.exists():
            kept.parent.mkdir(exist_ok=True)
            a, rate = tts.create(text, voice='am_michael', speed=speed, lang='en-us')
            sf.write(kept, a, rate)
        return sf.read(kept, dtype='float32')

    voice, seconds, sr = {}, {}, 24000
    for si, sc in enumerate(story['scenes']):
        for li, ln in enumerate(sc['lines']):
            a, sr = speak(ln.get('spoken') or ln['caption'], story.get('speed', 1.0))
            voice[(si, li)], seconds[(si, li)] = a, max(len(a) / sr, ln.get('min', 0))
    stage, sprite = Stage(FRAMES), cursor_sprite()
    tl, total = build_timeline(story, stage, seconds)
    strips = {e['caption']: caption_strip(e['caption']) for e in tl if not e['card']}
    cards = {k: card(k) for k in {e['card'] for e in tl if e['card']}}
    print(f'{total:.0f} s, {len(tl)} sentences')
    if stills:
        Path(stills).mkdir(parents=True, exist_ok=True)
        for i, e in enumerate(tl):
            fr = render(e, e['t1'] - 0.1, stage, strips, cards, sprite)
            Image.fromarray(fr).save(Path(stills) / f'{i:02d}.jpg', quality=88)
        return
    work = Path(tempfile.mkdtemp(prefix='video-'))
    enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-crf', '23', '-preset', 'medium', '-pix_fmt', 'yuv420p', str(work / 'v.mp4')], stdin=subprocess.PIPE)
    navy, n = np.full((H, W, 3), NAVY, np.uint8), int(round(total * FPS))
    starts = [e['t0'] for e in tl if e['line'] == 0]
    j = 0
    for i in range(n):
        ts = i / FPS
        while j + 1 < len(tl) and ts >= tl[j]['t1']:
            j += 1
        fr = render(tl[j], ts, stage, strips, cards, sprite)
        near = min((abs(ts - s) for s in starts + [total] if s > 0), default=9)      # short dip to navy between scenes
        if near < 0.25 or ts < 0.25:
            k = min(near, ts) / 0.25
            fr = cv2.addWeighted(fr, k, navy, 1 - k, 0)
        enc.stdin.write(fr.tobytes())
    enc.stdin.close()
    if enc.wait() != 0:
        raise SystemExit('ffmpeg failed')
    track = np.zeros(int(total * sr) + sr, np.float32)
    for e in tl:
        a = voice[(e['scene'], e['line'])]
        i0 = int(e['t0'] * sr)
        track[i0:i0 + len(a)] += a
    sf.write(work / 'a.wav', track[:int(total * sr)], sr)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(work / 'v.mp4'), '-i', str(work / 'a.wav'), '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '128k', '-shortest', '-movflags', '+faststart', '-map_metadata', '-1', out], check=True)

    def stamp(x):
        return f'{int(x // 3600):02d}:{int(x % 3600 // 60):02d}:{x % 60:06.3f}'.replace('.', ',')
    Path(out).with_suffix('.srt').write_text(''.join(f"{i}\n{stamp(e['t0'])} --> {stamp(e['say_end'])}\n{e['caption']}\n\n" for i, e in enumerate(tl, 1)))
    print(f'wrote {out}')


if __name__ == '__main__':
    args = sys.argv[1:]
    where = args.index('--stills') if '--stills' in args else None
    main(args[0], args[1], args[where + 1] if where is not None else None)
