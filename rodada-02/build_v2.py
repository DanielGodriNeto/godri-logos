# -*- coding: utf-8 -*-
"""Versoes A-E. Rodar: python -B build_v2.py (reusa ../rodada-01/build.py e a geometria original)."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, '..', 'rodada-01', 'build.py'), encoding='utf-8').read()
exec(_src.split('# ---------------------------------------------------------------- pixel: letras')[0])

def svg(vb, body, w, h): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="{w}" height="{h}">{body}</svg>'
def raster(s, w, h): return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=s.encode(), output_width=w, output_height=h))).convert("RGBA")
CFG = fishes(V)[0]
PROF = [(0, 0), (.012, .55), (.05, .84), (.14, .98), (.27, 1.0), (.5, .92), (.75, .72), (1.0, .46)]
PT = [(.06, 0, .05, .85, 0, .2), (.30, .15, .09, .72, .2, .22), (.56, -.2, .09, .62, -.3, .25), (.82, .1, .05, .5, .2, .22)]

def koi(kind, path, W, L, seed=2, pec=.085, bend=0.0, sp=1.1, patches=PT):
    spec = dict(path=path, W=W, prof=PROF, tail=dict(L=L, sp=sp, bend=bend), pec=pec, pec_t=.22, seed=seed,
                eye_t=.11, patches=patches if kind == 'k' else [])
    return kind, E.build_fish(E.Ctx(V), V, CFG, spec)

def C(*p): return E.catmull(list(p), 60)

def stem(x, kind, seed): return koi(kind, C((x, .145), (x + .012, .31), (x - .008, .50), (x, .70)), .078, .16, seed)

LET = {
    'G': [('o', GO), ('k', KO)],
    'O': [koi(k_, [(.5 + (x - .5) * .94, y) for x, y in E.arc_pts(.5, .5, .282, a0, a0 - 156, 300)], .084, .15, sd, .08)
          for k_, a0, sd in (('k', 50, 5), ('k', 230, 6))],
    'D': [stem(.27, 'o', 3),
          koi('k', C((.33, .19), (.50, .185), (.68, .27), (.755, .49), (.69, .71), (.53, .81), (.43, .815)), .078, .15, 4)],
    'R': [stem(.27, 'k', 7),
          koi('o', C((.44, .55), (.55, .63), (.64, .71), (.69, .76)), .070, .13, 8, .07),
          koi('k', C((.33, .19), (.51, .18), (.67, .25), (.70, .37), (.62, .49), (.50, .525), (.43, .525)), .074, .12, 9)],
    'I': [stem(.5, 'o', 11)],
}

def bbox(fs):
    u = np.zeros((V, V), np.uint8)
    for _, F in fs: u |= union(F)
    ys, xs = np.nonzero(u); return xs.min(), ys.min(), xs.max(), ys.max()

# ---------------------------------------------------------------- pintura (mesmo estilo do G)
def paint(fs, mode, col, ol, small):
    """mode 'cor' = cores do G; 'mono' = uma cor, manchas e olhos vazados."""
    o = ''
    for kind, F in fs:
        U, B = union(F), arr(F['body'])
        if small:
            U, B = dil(union(F, ('tail', 'body', 'pec')), small), dil(B, small)
        body, patch, shade, fin = (GOLD, None, GOLD_D, '#f7d26b') if kind == 'o' else (WHITE, RED, '#cfc8b8', CREAM)
        gap = 16
        if mode == 'cor':
            o += path(trace(dil(U, 34 if small else 16)), ol) + path(trace(U), fin)
            if not small: o += rays(F, shade, 9)
            o += path(trace(dil(B, 7) & U), ol if kind == 'k' else GOLD_D) + path(trace(B), body)
            if patch: o += path(trace(dil(arr(F['patch']), small) & B if small else arr(F['patch'])), patch)
            if not small:
                M = np.float32([[1, 0, -16], [0, 1, -20]])
                o += path(trace(B & (1 - cv2.warpAffine(B, M, (V, V)))), '#000', 'opacity="0.16"')
                o += eyes(F, 12 if kind == 'k' else 9, INK)
        else:  # ol = cor do fundo, para os recortes
            o += path(trace(dil(U, gap)), ol) + path(trace(U), col)
            if not small:
                if kind == 'k': o += path(trace(cv2.erode(arr(F['patch']), np.ones((13, 13), np.uint8))), ol)
                o += rays(F, ol, 10) + eyes(F, 13, ol)
    return o

GB = bbox(LET['G']); GH = GB[3] - GB[1]

def koiword(text, mode, col, ol, small=0, gap=70):
    x = 0; o = ''
    for ch in text:
        x0, y0, x1, y1 = bbox(LET[ch]); k = GH / (y1 - y0)
        o += f'<g transform="translate({x - x0*k:.1f} {-y0*k:.1f}) scale({k:.4f})">{paint(LET[ch], mode, col, ol, small)}</g>'
        x += (x1 - x0) * k + gap
    return o, x - gap

def gtext(text, col, weight=25):
    """Texto liso ao lado do G; altura das letras = 74% do G."""
    w, wd = word(text, col, weight, 42)
    k = GH * .74 / (100 + weight)
    return f'<g transform="translate({weight*k/2:.1f} {(GH - 100*k)/2:.1f}) scale({k:.4f})">{w}</g>', (wd + weight) * k

def lockup(v, color, t, small):
    bg, fg = THEMES[t]
    col = RED if color == 'vermelho' else fg
    ol = ('#05070a' if t == 'sumi' else INK) if color == 'cor' else bg
    mode = 'cor' if color == 'cor' else 'mono'
    if v in 'BE':
        return koiword('GODRI', mode, col, ol, small)
    mark, mw = koiword('G', mode, col, ol, small)
    txt, tw = gtext('GODRI' if v == 'C' else 'ODRI', fg, 30 if small else 25)
    gap = GH * (.2 if v == 'C' else .08)
    return mark + f'<g transform="translate({mw + gap:.1f} 0)">{txt}</g>', mw + gap + tw

VERS = {'A': 'G colorido + ODRI em texto', 'B': 'GODRI de koi, cores do G', 'C': 'koi de uma cor + GODRI em texto',
        'D': 'G de uma cor + ODRI em texto', 'E': 'GODRI de koi, uma cor'}

def render(v, color, t, h):
    small = 14 if h <= 40 else 0
    body, w = lockup(v, color, t, small)
    pad = 40; W, H = w + 2*pad, GH + 2*pad
    ph = h; pw = round(W * ph / H)
    s = svg(f'{-pad} {-pad} {W:.0f} {H:.0f}', body, pw, ph)
    return s, raster(s, pw, ph)

def font(n): return ImageFont.truetype('bahnschrift.ttf', n)
rows = []
for v, name in VERS.items():
    colors = ('cor',) if v in 'AB' else ('vermelho', 'tinta')
    for color in colors:
        row = Image.new('RGB', (2000, 380), SUMI); dr = ImageDraw.Draw(row)
        for i, t in enumerate(('sumi', 'washi')):
            bg, fg = THEMES[t]; x0 = i * 1000
            dr.rectangle([x0, 0, x0 + 999, 379], fill=bg)
            dr.text((x0 + 30, 16), f'{v}. {name}' + ('' if color == 'cor' else f' / {color}'), font=font(26), fill=fg)
            for h, tag, y in ((360, 'grande', 56), (40, '40px', 322)):
                s, img = render(v, color, t, h)
                stem_ = f'{v}-{color}-{t}-{tag}'
                open(os.path.join(HERE, stem_ + '.svg'), 'w', encoding='utf-8').write(s); img.save(os.path.join(HERE, stem_ + '.png'))
                if h == 360:
                    k = min(940 / img.width, 250 / img.height, 1)
                    img = img.resize((int(img.width*k), int(img.height*k)), Image.LANCZOS)
                    row.paste(img, (x0 + (1000 - img.width)//2, y + (250 - img.height)//2), img)
                else:
                    row.paste(img, (x0 + 30, y), img)
        rows.append(row)
al = Image.new('RGB', (2000, 384 * len(rows)), '#777777')
for i, r in enumerate(rows): al.paste(r, (0, 384*i))
al.save(os.path.join(HERE, 'todas.png'))
s, img = render('B', 'cor', 'sumi', 360); img2 = Image.new('RGB', img.size, SUMI); img2.paste(img, (0, 0), img)
print('ok', len(rows), img.size)
