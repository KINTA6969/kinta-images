"""サムネ1枚 + 表1枚 → 前回と同じテンポのリール（1080x1920, 11.0秒）
   0-1.0 サムネ / 1.0 白いカード / 1.23 見出し / 1.63 表の見出し行 / 1.83から0.117秒ごとに1行ずつ / 2.97 締めの枠 / 11.0まで表示
   各要素は3コマ（0.1秒）でふわっと出る"""
import sys, os, subprocess, numpy as np
from PIL import Image, ImageDraw
from detect import analyze

W, H, FPS = 1080, 1920, 30
TOTAL = 11.0
T_BLANK, T_TITLE, T_HDR, T_ROW0, ROW_STEP, T_CTA = 1.0, 1.233, 1.633, 1.833, 0.117, 2.967
FADE = 3  # frames

def note_bottom(white, l, r, cta_top, cb):
    inner = ~white[cta_top:cb, l+60:r-60]
    ys = np.where(inner.any(axis=1))[0]
    return cta_top + ys[-1] if len(ys) else cta_top

def build(key, table_png, thumb_png, outdir):
    img = Image.open(table_png).convert('RGB'); a = np.array(img).astype(int)
    R, G, B = a[...,0], a[...,1], a[...,2]
    white = (R > 238) & (G > 238) & (B > 238)
    d = analyze(table_png); hdr = d['hdr']
    lines = [y for y in d['lines'] if y > hdr[1] + 12]; assert len(lines) == 7, (key, lines)
    l, r = d['cardx']; tx0, tx1 = d['tx']; cb = d['card_bottom']
    deep = min(note_bottom(white, l, r, d['cta_top'], cb) + 10, cb - 4); safe = cb - 45
    yel = (R > 225) & (G > 195) & (B < 200) & (R - B > 50)
    yf = yel[:, l:r].mean(axis=1); pill_top = next(y for y in range(hdr[0]) if yf[y] > 0.1)
    def stage(cut):
        im = img.copy(); dr = ImageDraw.Draw(im)
        dr.rectangle([tx0 - 2, cut, tx1 + 2, safe], fill=(255,255,255))
        dr.rectangle([l + 45, cut, r - 45, deep], fill=(255,255,255))
        return im.resize((W, H), Image.LANCZOS)
    S = {'thumb': Image.open(thumb_png).convert('RGB').resize((W, H), Image.LANCZOS),
         'blank': stage(pill_top - 12), 'title': stage(hdr[0] - 4), 'hdr': stage(hdr[1] + 2)}
    for i, y in enumerate(lines): S[f'row{i+1}'] = stage(y + 1)
    S['full'] = img.resize((W, H), Image.LANCZOS)
    # timeline: (start_time, stage_name)
    tl = [(0.0, 'thumb'), (T_BLANK, 'blank'), (T_TITLE, 'title'), (T_HDR, 'hdr')]
    tl += [(T_ROW0 + ROW_STEP * i, f'row{i+1}') for i in range(7)]
    tl += [(T_CTA, 'full')]
    starts = [int(round(t * FPS)) for t, _ in tl]
    n = int(round(TOTAL * FPS))
    mp4 = f'{outdir}/{key}.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-f', 'lavfi', '-i', 'anullsrc=channel_layout=stereo:sample_rate=48000',
                          '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p',
                          '-c:a', 'aac', '-b:a', '64k', '-shortest', '-movflags', '+faststart', mp4], stdin=subprocess.PIPE)
    cur = 0
    for f in range(n):
        while cur + 1 < len(starts) and f >= starts[cur + 1]: cur += 1
        name = tl[cur][1]; im = S[name]
        if cur > 1 and f - starts[cur] < FADE:   # サムネ→カードはカット、それ以外はフェード
            k = (f - starts[cur] + 1) / FADE
            im = Image.blend(S[tl[cur-1][1]], im, k)
        p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait()
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'default=noprint_wrappers=1:nokey=1', mp4], capture_output=True, text=True)
    return mp4, r.stdout.strip()

if __name__ == '__main__':
    key, table, thumb, outdir = sys.argv[1:5]
    print(build(key, table, thumb, outdir))
