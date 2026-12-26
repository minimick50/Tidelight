# quality.py : the sums behind quality.sh
import glob, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageChops, ImageStat
P = os.environ.get('TL_P', '/home/user/tidelight')
KEPT = os.path.dirname(os.path.abspath(__file__)) + '/quality.json'
SLACK = 0.985  # what a model may lose when it is only made again

def sound(f):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=sample_rate,channels:format=duration,size', '-of', 'json', f], capture_output=True, text=True)
    d = json.loads(r.stdout)
    long = max(float(d['format']['duration']), 0.01)
    return {'seconds': round(long, 2), 'rate': int(d['streams'][0]['sample_rate']), 'channels': d['streams'][0]['channels'], 'bytes a second': round(int(d['format']['size']) / long)}

def measure(models, out):
    now = json.load(open(models))
    for f in sorted(glob.glob(P + '/art/**/*', recursive=True)):
        if f.endswith(('.webp', '.png', '.jpg')):
            w, h = Image.open(f).size
            now['picture ' + os.path.relpath(f, P + '/art')] = {'wide': w, 'high': h, 'bytes a dot': round(os.path.getsize(f) / (w * h), 4)}
    files = sorted(glob.glob(P + '/audio/**/*.ogg', recursive=True))
    with ThreadPoolExecutor(4) as pool:
        for f, d in zip(files, pool.map(sound, files)):
            now['sound ' + os.path.relpath(f, P + '/audio')] = d
    json.dump(now, open(out, 'w'))

def worse(was, now):
    bad = []
    for k, v in was.items():
        n = now.get(k)
        if k == 'movements':
            bad += ['the movement "%s" is gone' % m for m in v if m not in (n or {})]
        elif k == 'from afar':
            bad += ['from afar (step %d) %d triangles, was %d' % (i + 1, b, a) for i, (a, b) in enumerate(zip(v, n)) if b < a * SLACK - 2]
        elif k in ('triangles', 'corners'):
            if n < v * SLACK - 2: bad.append('%s %d, was %d' % (k, n, v))
        elif k in ('bytes a dot', 'bytes a second'):
            if n < v * 0.9: bad.append('packed tighter: %s %s, was %s' % (k, n, v))
        elif k == 'seconds':
            if n < v * 0.9: bad.append('shorter: %s s, was %s' % (n, v))
        elif n is None or n < v: bad.append('%s %s, was %s' % (k, n, v))
    return bad

def check(now, kept):
    bad = {}
    for name, was in kept['least'].items():
        if name not in now: bad[name] = ['is gone']
        else:
            w = worse(was, now[name])
            if w: bad[name] = w
    return bad

def higher(a, b):
    if isinstance(a, dict): return {k: higher(a[k], b[k]) if k in a and k in b else (b.get(k, a.get(k))) for k in {**a, **b}}
    if isinstance(a, list): return [max(x, y) for x, y in zip(a, b)]
    return max(a, b)

def save(kept):
    with open(KEPT, 'w') as o:
        o.write('{"accepted": ' + json.dumps(kept['accepted'], indent=1) + ',\n"least": {\n')
        o.write(',\n'.join(json.dumps(k) + ': ' + json.dumps(v) for k, v in sorted(kept['least'].items())) + '\n}}\n')

def fine(im):
    # how much fine detail a picture has: what is left of it when a slightly blurred copy is taken away
    g = im.convert('L')
    return ImageStat.Stat(ImageChops.difference(g, g.resize((g.width // 2, g.height // 2), Image.BOX).resize(g.size, Image.BILINEAR))).mean[0]

def other_colours(a, b):
    # how much of a picture has quite another colour than it had, in squares (things that move about are smaller than that)
    a, b = a.resize((40, 22), Image.BOX), b.resize((40, 22), Image.BOX)
    pa, pb = a.load(), b.load()
    return sum(max(abs(pa[x, y][i] - pb[x, y][i]) for i in range(3)) > 40 for x in range(40) for y in range(22)) / 880.0

def pictures(old, new, out, names):
    for f in sorted(glob.glob(old + '/*.webp')):
        n = os.path.basename(f)[:-5]
        g = '%s/%s.png' % (new, n)
        if names and n not in names: continue
        if not os.path.exists(g):
            print('NO NEW PICTURE:', n)
            continue
        a, b = Image.open(f).convert('RGB'), Image.open(g).convert('RGB')
        b = b.resize(a.size, Image.LANCZOS) if a.size != b.size else b
        d = fine(b) / fine(a)
        c = other_colours(a, b)
        s = Image.new('RGB', (a.width * 2 + 12, a.height), (255, 0, 255))
        s.paste(a, (0, 0)); s.paste(b, (a.width + 12, 0)); s.save('%s/%s.png' % (out, n))
        print('%s/%s.png  fine detail %d %% of what it was, another colour on %.1f %%%s%s' % (out, n, round(d * 100), c * 100, '   LESS DETAIL: look at it' if d < 0.93 else '', '   OTHER COLOURS: look at it' if c > 0.03 else ''))

what = sys.argv[1]
if what == 'measure': measure(sys.argv[2], sys.argv[3])
elif what == 'pictures': pictures(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5:])
elif what == 'reference':
    for f in sorted(glob.glob(sys.argv[2] + '/*.png')):
        Image.open(f).convert('RGB').resize((1280, 720), Image.LANCZOS).save('%s/%s.webp' % (sys.argv[3], os.path.basename(f)[:-4]), quality=84, method=6)
else:
    now = json.load(open(sys.argv[2]))
    kept = json.load(open(KEPT)) if os.path.exists(KEPT) else {'accepted': [], 'least': {}}
    if what == 'accept':
        names, why = [n.strip() for n in sys.argv[3].split(',')], sys.argv[4]
        assert all(n in kept['least'] for n in names) and len(why) > 15, 'which one, and why?'
        kept['accepted'].append('%s: %s' % (', '.join(names), why))
        for name in names:
            del kept['least'][name]
            if name in now: kept['least'][name] = now[name]
        save(kept)
        print('noted:', len(names))
        sys.exit()
    bad = check(now, kept)
    for name, l in bad.items(): print('WORSE THAN IT WAS  %s: %s' % (name, '; '.join(l)))
    if bad: sys.exit(1)
    if what == 'keep':
        for name, d in now.items(): kept['least'][name] = higher(kept['least'][name], d) if name in kept['least'] else d
        save(kept)
    print('quality ok: %d models, %d pictures, %d sounds, none lower than before' % tuple(sum(k.startswith(w) for k in now) for w in ('model', 'picture', 'sound')))
