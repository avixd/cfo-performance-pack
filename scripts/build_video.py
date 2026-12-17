"""Build the narrated walkthrough video (about 3 minutes, 1280x720, 30 fps) from page captures of the published report.

The page frames are captured from the report published in the Power BI service (docs/video/service-frames: canvas only, the
viewer greeting replaced by "Hello", scaled to 1291x725). Pass another folder as a third argument to use other captures,
for example docs/images (Power BI Desktop).

Voice: Kokoro-82M (Apache 2.0) through the `kokoro-onnx` package. Download the two model files once from
https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0 (kokoro-v1.0.int8.onnx, voices-v1.0.bin)
and pass their folder:   python -I scripts/build_video.py <model-folder> <output.mp4>
Needs ffmpeg, Pillow, numpy, soundfile and kokoro-onnx. Captions are burnt in, and an .srt file is written alongside.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / 'docs' / 'video' / 'service-frames'
DOCS = ROOT / 'docs'
W, H, FPS = 1280, 720, 30
NAVY, INK, PAPER, ACCENT, MUTED = (31, 58, 95), (31, 42, 55), (244, 240, 232), (127, 176, 230), (91, 102, 118)
FONT = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
FONT_REG = '/usr/share/fonts/opentype/inter/Inter-Regular.otf'
GAP = 0.3     # seconds of silence between sentences
TAIL = 0.8    # seconds held after the last sentence of a scene

# Each scene: (visual, [(caption, spoken), ...]). Visual is ('img', file, end_view) or ('card', kind).
# end_view = (centre x, centre y, width) in the 1291x725 capture; the camera eases from the full page to it.
SCENES = [
    (('card', 'title'), [
        ('This is the CFO Performance Pack.', 'This is the C F O Performance Pack.'),
        ('A month-end reporting pack for a fictional Canadian group, built in Power BI entirely as code.',
         'A month-end reporting pack for a fictional Canadian group, built in Power B I entirely as code.')]),
    (('img', '01-company-overview.jpg', (905, 260, 760)), [
        ('October 2026: seven months into the year, revenue is 22% above budget.',
         'October twenty twenty-six. Seven months into the fiscal year, revenue is twenty-two percent above budget.'),
        ('The board will hear "we beat budget". The pack tests whether that is true in the way that matters.',
         'The board will hear: we beat budget. The pack tests whether that is true, in the way that matters.')]),
    (('img', '02-executive-summary.jpg', (745, 190, 1060)), [
        ('Most of the beat comes from Europe, budgeted before it joined, and Australia, which has no budget.',
         'Most of the beat comes from Europe, which was budgeted before it joined, and Australia, which has no budget at all.'),
        ('North America, four-fifths of revenue, is +1.3% on revenue and CAD 870K below budget on EBITDA.',
         'North America, four fifths of revenue, is just one point three percent above budget, and eight hundred and seventy thousand dollars below it on EBITDA.')]),
    (('img', '04-income-statement.jpg', (560, 360, 820)), [
        ('Operating expenses ran CAD 3.3M over budget: costs absorbed 89% of the revenue beat.',
         'Operating expenses ran three point three million dollars over budget. Costs absorbed eighty-nine percent of the revenue beat.'),
        ('EBITDA margin is 30.5%, against 34.8% budgeted.',
         'EBITDA margin is thirty point five percent, against thirty-four point eight budgeted.')]),
    (('img', '10-revenue-flow.jpg', (745, 330, 1080)), [
        ('Every page follows the same selectors, and every title and comment is a DAX measure that rewrites itself.',
         'Every page follows the same selectors, and every title and comment is a DAX measure that rewrites itself.'),
        ('This revenue flow is drawn by a single measure.', 'This revenue flow is drawn by a single measure.')]),
    (('img', '13-ledger-detail.jpg', (620, 330, 900)), [
        ('Any statement line drills through to the ledger rows behind it,',
         'Any statement line drills through to the ledger rows behind it,'),
        ('in local currency, with the exchange rate and the source file. The total ties to the statement.',
         'in local currency, with the exchange rate and the source file. And the total ties back to the statement.')]),
    (('img', '09-cash-flow.jpg', (470, 360, 760)), [
        ('The indirect cash-flow statement ties to the balance sheet.',
         'The indirect cash-flow statement ties to the balance sheet.'),
        ('Operations generated CAD 8.4M, yet cash fell CAD 1.2M.',
         'Operations generated eight point four million dollars, yet cash fell by one point two million.'),
        ('A CAD 9.3M retained-earnings movement the ledger does not explain stays on its own line, so the statement still ties.',
         'A nine point three million dollar movement in retained earnings, which the ledger does not explain, stays on its own line, so the statement still ties.')]),
    (('img', '12-rolling-forecast.jpg', (960, 500, 760)), [
        ('The rolling forecast does not assume a method.', 'The rolling forecast does not just assume a method.'),
        ('Five methods are replayed against last year; the lowest error, 10%, is recommended.',
         'Five methods are replayed against last year, and the one with the lowest error, ten percent, is recommended.')]),
    (('img', '06-data-quality.jpg', (480, 330, 800)), [
        ('Faults seeded into the source, such as duplicates, missing departments and a changed file layout,',
         'Faults seeded into the source data, such as duplicate rows, missing departments and a changed file layout,'),
        ('are all detected and reconciled on the data-quality page.',
         'are all detected, and reconciled, on the data-quality page.'),
        ('Two gaps left in the source are named there, with cause and owner, and flagged on the executive pages.',
         'Two gaps left in the source are named there, with their cause and owner, and flagged on the executive pages.')]),
    (('card', 'code'), [
        ('525 measures live as reviewable TMDL text; every page and colour is generated from Python, in the open PBIP format.',
         'Five hundred and fourteen measures live as reviewable T M D L text, and every page and colour is generated from Python, in the open P B I P format.'),
        ('Tests run on every push, and the data rebuilds byte for byte from Microsoft\'s public sample.',
         'Tests run on every push, and the data rebuilds byte for byte from Microsoft\'s public sample.')]),
    (('card', 'brief'), [
        ('The findings fit on one page: an executive brief with four actions.',
         'The findings fit on one page: an executive brief, with four actions.')]),
    (('card', 'prod'), [
        ('The repo also documents the path to production:', 'The repository also documents the path to production:'),
        ('dev, test and prod workspaces, incremental refresh, security and labels, mapped to BCBS 239.',
         'development, test and production workspaces, incremental refresh, row-level security and sensitivity labels, all mapped to B C B S two three nine.')]),
    (('card', 'close'), [
        ('Fictional data, real method. The full project is on GitHub.', 'Fictional data. Real method. The full project is on GitHub.')]),
]


def font(size, bold=True):
    return ImageFont.truetype(FONT if bold else FONT_REG, size)


def card(kind):
    im = Image.new('RGB', (W, H), NAVY if kind in ('title', 'close', 'code', 'prod') else PAPER)
    d = ImageDraw.Draw(im)
    if kind == 'title':
        d.text((90, 250), 'CFO Performance Pack', font=font(64), fill='white')
        d.text((92, 340), 'Month-end reporting for a fictional Canadian group', font=font(30, False), fill=ACCENT)
        d.text((92, 385), 'Power BI, built entirely as code', font=font(30, False), fill=ACCENT)
        d.text((92, 470), 'Recorded from the published report in the Power BI service', font=font(20, False), fill=(190, 200, 215))
        d.text((92, 500), 'Fictional company · Microsoft AdventureWorksDW sample data', font=font(20, False), fill=(190, 200, 215))
    elif kind == 'code':
        d.text((90, 110), 'Built as code', font=font(48), fill='white')
        rows = [('525', 'DAX measures, plus a calculation group'), ('13', 'report pages, generated in PBIR'),
                ('1', 'Python generator writes every report page (PBIR)'), ('CI', 'privacy scan and model tests on every push'),
                ('SHA-256', 'data rebuilt byte for byte from the public sample')]
        for i, (k, v) in enumerate(rows):
            y = 220 + i * 72
            d.text((90, y), k, font=font(36), fill=ACCENT)
            d.text((300, y + 6), v, font=font(28, False), fill='white')
    elif kind == 'brief':
        page = Image.open(DOCS / 'brief-page.png').convert('RGB')
        page = page.crop((0, 0, page.width, int(page.width * 0.62)))
        page = page.resize((int(page.width * H / page.height * 0.92), int(H * 0.92)))
        im.paste(page, ((W - page.width) // 2, int(H * 0.04)))
    elif kind == 'prod':
        d.text((90, 110), 'Path to production', font=font(48), fill='white')
        rows = ['Git integration, Dev → Test → Prod deployment pipeline', 'Incremental refresh (or Direct Lake on Fabric)',
                'Row-level and object-level security, Entra ID groups', 'Purview sensitivity labels that follow exports',
                'BCBS 239 principles mapped to evidence and gaps']
        for i, r in enumerate(rows):
            d.text((90, 220 + i * 70), '•', font=font(32), fill=ACCENT)
            d.text((130, 222 + i * 70), r, font=font(30, False), fill='white')
        d.text((90, 600), 'docs/09-production-architecture.md', font=font(22, False), fill=(190, 200, 215))
    elif kind == 'close':
        d.text((90, 270), 'Fictional data. Real method.', font=font(56), fill='white')
        d.text((92, 360), 'github.com/avixd/cfo-performance-pack', font=font(32, False), fill=ACCENT)
    return im


def ease(t):
    return t * t * (3 - 2 * t)


def view_at(src, end, t):
    """Crop of src (16:9) eased from the full image to end=(cx, cy, w)."""
    sw, sh = src.size
    cx0, cy0, w0 = sw / 2, sh / 2, min(sw, sh * 16 / 9)
    cx1, cy1, w1 = end
    e = ease(t)
    w = w0 + (w1 - w0) * e
    h = w * 9 / 16
    cx, cy = cx0 + (cx1 - cx0) * e, cy0 + (cy1 - cy0) * e
    cx = min(max(cx, w / 2), sw - w / 2)
    cy = min(max(cy, h / 2), sh - h / 2)
    return (max(0.0, cx - w / 2), max(0.0, cy - h / 2), min(sw, cx + w / 2), min(sh, cy + h / 2))


def caption(frame, text):
    if not text:
        return frame
    d = ImageDraw.Draw(frame, 'RGBA')
    f = font(26)
    words, lines, cur = text.split(), [], ''
    for wd in words:
        trial = (cur + ' ' + wd).strip()
        if d.textlength(trial, font=f) > W - 200:
            lines.append(cur)
            cur = wd
        else:
            cur = trial
    lines.append(cur)
    lh = 36
    top = H - 40 - lh * len(lines) - 16
    d.rounded_rectangle((80, top, W - 80, H - 32), radius=10, fill=(20, 28, 40, 215))
    for i, ln in enumerate(lines):
        tw = d.textlength(ln, font=f)
        d.text(((W - tw) / 2, top + 10 + i * lh), ln, font=f, fill='white')
    return frame


def main(model_dir, out):
    from kokoro_onnx import Kokoro
    tts = Kokoro(str(Path(model_dir) / 'kokoro-v1.0.int8.onnx'), str(Path(model_dir) / 'voices-v1.0.bin'))
    work = Path(tempfile.mkdtemp(prefix='video-'))
    # brief page image for its card
    import pypdfium2
    pypdfium2.PdfDocument(str(ROOT / 'docs' / 'CFO-Executive-Brief.pdf'))[0].render(scale=2).to_pil().save(DOCS / 'brief-page.png')
    audio_all, srt, clock, parts = [], [], 0.0, []
    for n, (visual, lines) in enumerate(SCENES):
        clips, cues, t = [], [], 0.0
        for cap, spoken in lines:
            a, sr = tts.create(spoken, voice='am_michael', speed=1.0, lang='en-us')
            cues.append((t, t + len(a) / sr, cap))
            clips += [a, np.zeros(int(GAP * sr), dtype=a.dtype)]
            t += len(a) / sr + GAP
        dur = t - GAP + TAIL
        scene_audio = np.concatenate(clips)[: int(dur * sr)]
        scene_audio = np.pad(scene_audio, (0, max(0, int(dur * sr) - len(scene_audio))))
        audio_all.append(scene_audio)
        for s, e, c in cues:
            srt.append((clock + s, clock + e, c))
        clock += dur
        if visual[0] == 'img':
            src = Image.open(IMG / visual[1]).convert('RGB')
            end = visual[2]
        else:
            src, end = card(visual[1]), None
        nframes = int(round(dur * FPS))
        tmp, final = work / f's{n:02d}.tmp.mp4', work / f's{n:02d}.mp4'
        enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                                '-i', '-', '-c:v', 'libx264', '-crf', '20', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', str(tmp)],
                               stdin=subprocess.PIPE)
        for i in range(nframes):
            ts = i / FPS
            if end:
                box = view_at(src, end, min(1.0, ts / max(dur - 1.0, 1.0)))
                fr = src.resize((W, H), Image.LANCZOS, box=box)
            else:
                fr = src.copy()
            cap = next((c for s, e, c in cues if s <= ts < e + GAP), '')
            fr = caption(fr, cap)
            if ts < 0.4:     # fade in from navy
                fr = Image.blend(Image.new('RGB', (W, H), NAVY), fr, ts / 0.4)
            elif dur - ts < 0.4:
                fr = Image.blend(Image.new('RGB', (W, H), NAVY), fr, max(0.0, (dur - ts) / 0.4))
            enc.stdin.write(fr.tobytes())
        enc.stdin.close()
        if enc.wait() != 0:
            raise SystemExit(f'ffmpeg failed on scene {n}')
        tmp.rename(final)
        parts.append(final)
        print(f'scene {n}: {dur:.1f}s')
    (DOCS / 'brief-page.png').unlink()
    sf.write(work / 'voice.wav', np.concatenate(audio_all), sr)
    (work / 'list.txt').write_text(''.join(f"file '{p}'\n" for p in parts))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', str(work / 'list.txt'), '-c', 'copy',
                    str(work / 'video.mp4')], check=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(work / 'video.mp4'), '-i', str(work / 'voice.wav'), '-map', '0:v',
                    '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '128k', '-shortest', '-movflags', '+faststart', out], check=True)

    def ts(x):
        h, m, s = int(x // 3600), int(x % 3600 // 60), x % 60
        return f'{h:02d}:{m:02d}:{s:06.3f}'.replace('.', ',')
    Path(out).with_suffix('.srt').write_text(''.join(f'{i}\n{ts(s)} --> {ts(e)}\n{c}\n\n' for i, (s, e, c) in enumerate(srt, 1)))
    print(f'wrote {out} ({clock:.0f} s)')


if __name__ == '__main__':
    if len(sys.argv) > 3:
        IMG = Path(sys.argv[3]).resolve()
    main(sys.argv[1], sys.argv[2])
