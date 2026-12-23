# -*- coding: utf-8 -*-
"""Pixel art: um so tamanho de pixel; ampliacao so por inteiro. Rodar: python -B build_v4.py"""
import functools, os
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, '..', 'rodada-01', 'build.py'), encoding='utf-8').read()
exec(_src.split('# ---------------------------------------------------------------- vetor')[0])
exec(_src[_src.index('def arcp('):_src.index('def word(')])
exec(_src[_src.index('def outline(img, col):'):_src.index('def one_bit(')])
exec(_src[_src.index('def pix_svg(img):'):_src.index('def svg(vb')])
from directions import RD, WH, GD, PA

PROF = [(0, 0), (.012, .55), (.05, .84), (.14, .98), (.27, 1.0), (.5, .92), (.75, .72), (1.0, .46)]
PT = [(.06, 0, .05, .85, 0, .2), (.30, .15, .09, .72, .2, .22), (.56, -.2, .09, .62, -.3, .25), (.82, .1, .05, .5, .2, .22)]
C = lambda *p: E.catmull(list(p), 60)
def K(kind, path, W, L, seed, pec=.085): return dict(kind=kind, path=path, W=W, L=L, seed=seed, pec=pec)
def stem(x, kind, seed): return K(kind, C((x, .145), (x + .012, .31), (x - .008, .50), (x, .70)), .078, .16, seed)
LET = {
 'O': [K(k, [(.5 + (x - .5) * .94, y) for x, y in E.arc_pts(.5, .5, .282, a, a - 156, 300)], .084, .15, sd, .08)
       for k, a, sd in (('kohaku', 50, 5), ('kohaku', 230, 6))],
 'D': [stem(.27, 'ogon', 3), K('kohaku', C((.33, .19), (.50, .185), (.68, .27), (.755, .49), (.69, .71), (.53, .81), (.43, .815)), .078, .15, 4)],
 'R': [stem(.27, 'kohaku', 7), K('ogon', C((.44, .55), (.55, .63), (.64, .71), (.69, .76)), .070, .13, 8, .07),
       K('kohaku', C((.33, .19), (.51, .18), (.67, .25), (.70, .37), (.62, .49), (.50, .525), (.43, .525)), .074, .12, 9)],
 'I': [stem(.5, 'ogon', 11)],
}
LOG = {}
def nb(m, g):  # vizinhanca quadrada: pega tambem diagonal
    return cv2.dilate(np.pad(m.astype(np.uint8), g), np.ones((2*g+1, 2*g+1), np.uint8))[g:-g, g:-g] > 0

def shift(a, dx, dy):
    o = np.zeros_like(a); h, w = a.shape[:2]
    o[max(dy,0):h+min(dy,0), max(dx,0):w+min(dx,0)] = a[max(-dy,0):h+min(-dy,0), max(-dx,0):w+min(-dx,0)]
    return o

def largest(m):
    n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8)
    return m if n <= 2 else lab == 1 + st[1:, 4].argmax()

def separate(layers, S, tag):
    """De cima (ultimo pintado) para baixo: desloca e apara o minimo para deixar g pixels de vao."""
    g = 1 if S <= 40 else 2
    layers = [np.pad(np.array(l), ((6, 6), (6, 6), (0, 0))) for l in layers]
    out, occ, rep = [], None, []
    for l in reversed(layers):
        total = int((l[:, :, 3] > 0).sum())
        if occ is None: best = (0, 0, 0, l, l[:, :, 3] > 0)
        else:
            best = None
            for dx in range(-4, 5):
                for dy in range(-4, 5):
                    a = shift(l, dx, dy); m = largest((a[:, :, 3] > 0) & ~occ)
                    cost = (3 if tag == 'G' else 1) * (total - int(m.sum())) + 4 * abs(dx) + (6 if tag == 'G' else 4) * abs(dy)
                    if best is None or cost < best[0]: best = (cost, dx, dy, a, m)
        _, dx, dy, a, m = best
        a = a.copy(); a[~m] = 0
        rep.append((dx, dy, total - int(m.sum()), total))
        out.append(a); occ = nb(m, g) if occ is None else occ | nb(m, g)
    ms = [a[:, :, 3] > 0 for a in out]
    for i in range(len(ms)):
        for j in range(i): assert not (nb(ms[i], g) & ms[j]).any(), (tag, 'encostou')
    comp = sum(a for a in out)
    n = cv2.connectedComponents((comp[:, :, 3] > 0).astype(np.uint8), connectivity=8)[0] - 1
    assert n == len(out), (tag, 'componentes', n, len(out))
    gap = min(int(cv2.distanceTransform((~ms[i]).astype(np.uint8), cv2.DIST_C, 3)[ms[j]].min()) - 1
              for i in range(len(ms)) for j in range(i)) if len(ms) > 1 else None
    LOG[(tag, S)] = (gap, rep[::-1])
    return Image.fromarray(comp, 'RGBA')

def pixel_fish(S):
    cfg, fs = fishes(S)
    ls = []
    for F in fs:
        cv = SC.Canvas(S); SC.paint_fish(cv, F, cfg, A['kinds'][F['spec']['kind']], 1, F['spec']['kind']); ls.append(canvas_img(cv, S))
    return separate(ls, S, 'G')

def canvas_img(cv, S):
    img = Image.new('RGBA', (S, S))
    for y in range(S):
        for x in range(S):
            if cv.px[y][x]: img.putpixel((x, y), E.rgb(cv.px[y][x]) + (255,))
    return img

def layers_at(S, ch, f):
    cfg, ls = SC.cfg_for(S), []
    z = lambda p: (.5 + (p[0] - .5) * f, .5 + (p[1] - .5) * f)
    for n, s in enumerate(LET[ch], 1):
        spec = dict(path=[z(p) for p in s['path']], W=s['W'] * f, prof=PROF, tail=dict(L=s['L'] * f, sp=1.1, bend=0.0),
                    pec=s['pec'] * f, pec_t=.22, seed=s['seed'], eye_t=.11, patches=PT if s['kind'] == 'kohaku' else [])
        cv = SC.Canvas(S)
        SC.paint_fish(cv, E.build_fish(E.Ctx(S), S, cfg, spec), cfg, A['kinds'][s['kind']], n, s['kind'])
        ls.append(canvas_img(cv, S))
    return ls

@functools.lru_cache(None)
def gmark(S):
    m = pixel_fish(S); return m.crop(m.getbbox())

@functools.lru_cache(None)
def koiletter(S, ch):
    h = gmark(S).height
    ls = layers_at(S, ch, 1.0)
    u = ls[0].copy()
    for l in ls[1:]: u.alpha_composite(l)
    b = u.getbbox()
    f = h / (b[3] - b[1])
    while True:
        m = separate(layers_at(S, ch, f), S, ch); m = m.crop(m.getbbox())
        if m.height <= h: return m
        f *= .98

def mono(img, col):
    """So os pixels do original: manchas, olhos e contorno viram vazado."""
    a = np.array(img); op = a[:, :, 3] > 0
    def is_(cols): return op & np.any([(a[:, :, :3] == E.rgb(c)).all(2) for c in cols], axis=0)
    k3 = np.ones((3, 3), np.uint8)
    ol = is_([PA['ol']])
    edge = ol & (cv2.dilate(np.pad((~op).astype(np.uint8), 1, constant_values=1), k3)[1:-1, 1:-1] > 0)
    sil = op & ~edge
    core = cv2.erode(np.pad(sil.astype(np.uint8), 1), k3)[1:-1, 1:-1] > 0
    keep = sil & ~(core & (is_(RD) | ol))  # manchas vazadas so por dentro: contorno do G fica inteiro
    out = np.zeros_like(a); out[keep] = E.rgb(col) + (255,)
    n, lab, st, _ = cv2.connectedComponentsWithStats((out[:, :, 3] > 0).astype(np.uint8), connectivity=8)
    print('mono comps', img.size, [int(x) for x in st[1:, 4]])
    for i in range(1, n):
        if st[i, 4] < 8: out[lab == i] = 0
    return Image.fromarray(out, 'RGBA')

# ---------------------------------------------------------------- letras de texto, pixel nativo
def geo(ch, style):
    """(largura, tracos) em altura 1."""
    if style in ('bloco', 'chanfro'):
        c = .0 if style == 'bloco' else .22
        def box(w, l=True):
            a = c if l else 0
            return [(a, 0), (w - c, 0), (w, c), (w, 1 - c), (w - c, 1), (a, 1), (0, 1 - a), (0, a), (a, 0)]
        return {'G': (.72, [[(.72, c), (.72 - c, 0), (c, 0), (0, c), (0, 1 - c), (c, 1), (.72 - c, 1), (.72, 1 - c), (.72, .52), (.4, .52)]]),
                'O': (.72, [box(.72)]), 'D': (.70, [box(.70, False) if style == 'chanfro' else [(0, 0), (.46, 0), (.70, .24), (.70, .76), (.46, 1), (0, 1), (0, 0)]]),
                'R': (.66, [[(0, 1), (0, 0), (.66 - c, 0), (.66, c), (.66, .54 - c), (.66 - c, .54), (0, .54)], [(.34, .54), (.66, .86), (.66, 1)]]),
                'I': (0, [[(0, 0), (0, 1)]])}[ch]
    w, st = GLY[ch]
    return w / 100, [[(x / 100, y / 100) for x, y in s] for s in st]

def glyph(ch, style, H, w):
    gw, strokes = geo(ch, style)
    ih = H - w; iw = round(gw * ih)
    m = np.zeros((H, iw + w), np.uint8)
    brush = np.ones((w, w), np.uint8) if style in ('bloco', 'chanfro') else cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (w, w))
    line_ = np.zeros_like(m)
    for s in strokes:
        pts = np.array([(round(x * ih) + w // 2, round(y * ih) + w // 2) for x, y in s], np.int32)
        cv2.polylines(line_, [pts], False, 1, 1, cv2.LINE_8)
    m = cv2.dilate(line_, brush)
    if style == 'serifa' and ch in 'DRI':
        m = np.pad(m, ((0, 0), (2, 2)))
        ys = (0, H - max(3, w // 2 + 1))
        xs = [0] if ch in 'DR' else [0]
        for y in ys:
            m[y:y + max(3, w // 2 + 1), 0:w + 4] = 1
        if ch == 'R': m[ys[1]:, m.shape[1] - w - 4:] = 1
    return m.astype(bool)

def text(txt, style, H, w, col, gap, fill='liso', shade=None, seed=1):
    gs = [glyph(c, style, H, w) for c in txt]
    W = sum(g.shape[1] for g in gs) + gap * (len(gs) - 1)
    a = np.zeros((H, W), bool); x = 0
    for g in gs: a[:, x:x + g.shape[1]] |= g; x += g.shape[1] + gap
    rgb_ = np.zeros((H, W, 4), np.uint8)
    rgb_[a] = E.rgb(col) + (255,)
    if shade:  # 1 px de sombra embaixo/direita, como nos peixes
        inner = a & np.roll(np.pad(a, 1), (-1, -1), (0, 1))[1:-1, 1:-1]
        rgb_[a & ~inner] = E.rgb(shade) + (255,)
    if fill == 'manchas':
        rnd = np.random.default_rng(seed); x = 0
        yy, xx = np.mgrid[0:H, 0:W]
        for g in gs:
            for fy in (rnd.uniform(.08, .3), rnd.uniform(.6, .9)):
                cx, cy = x + rnd.uniform(0, g.shape[1]), fy * H
                rx, ry = H * .2, H * .14
                p = a & (((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 < 1) & (xx >= x) & (xx < x + g.shape[1])
                rgb_[p] = E.rgb(RD[1]) + (255,)
            x += g.shape[1] + gap
    return Image.fromarray(rgb_, 'RGBA')

# ---------------------------------------------------------------- composicoes
def row(items, gap, h=None):
    h = h or max(i.height for i in items)
    W = sum(i.width for i in items) + gap * (len(items) - 1)
    c = Image.new('RGBA', (W, h)); x = 0
    for i in items: c.alpha_composite(i, (x, (h - i.height) // 2)); x += i.width + gap
    return c

def lockup(n, color, t, small):
    S = 40 if small else 64
    bg, fg = THEMES[t]
    col = RED if color == 'vermelho' else fg
    g = gmark(S); h = g.height
    H = round(h * .74); w = max(5, round(H * .2) | 1); gap = 2 if small else 4
    ink = '#05070a' if t == 'sumi' else PA['ol']
    def T(s, style='redonda', ww=w, HH=H, **kw):
        im = text(s, style, HH, ww, fg, gap, **kw)
        return outline(im, ink) if kw.get('fill') == 'manchas' else im
    def koiword(monocol=None):
        ls = [g] + [koiletter(S, c) for c in 'ODRI']
        if monocol: ls = [mono(i, monocol) for i in ls]
        return row(ls, 2 if small else 3)
    near = 1 if small else 3
    if n == 1: return row([g, T('ODRI')], near)
    if n == 2: return koiword()
    if n == 3: return row([mono(g, col), T('GODRI')], near * 2)
    if n == 4: return row([mono(g, col), T('ODRI')], near)
    if n == 5: return koiword(col)
    if n == 6: return row([g, T('ODRI', 'bloco')], near)
    if n == 7: return row([g, T('ODRI', 'chanfro')], near)
    if n == 8:
        im = text('ODRI', 'redonda', H, w + 2, WH[0] , gap, fill='manchas', shade=WH[2], seed=4)
        return row([g, outline(im, ink)], near)
    if n == 9:
        S2 = 24 if small else 64
        g2 = gmark(S2)
        txt = text('GODRI', 'redonda', 13 if small else 24, 3 if small else 5, fg, 2 if small else 3)
        c = Image.new('RGBA', (max(g2.width, txt.width), g2.height + txt.height + (1 if small else 5)))
        c.alpha_composite(g2, ((c.width - g2.width) // 2, 0)); c.alpha_composite(txt, ((c.width - txt.width) // 2, c.height - txt.height))
        return c
    if n == 10:
        m = mono(g, WHITE); side = min(h + 4, 40) if small else h + 10
        seal_ = Image.new('RGBA', (side, side)); d = ImageDraw.Draw(seal_)
        k = 2 if small else 4   # cantos em degrau
        d.rectangle([k, 0, side - 1 - k, side - 1], fill=RED); d.rectangle([0, k, side - 1, side - 1 - k], fill=RED)
        d.rectangle([k // 2, k // 2, side - 1 - k // 2, side - 1 - k // 2], fill=RED)
        seal_.alpha_composite(m, ((side - m.width) // 2, (side - m.height) // 2))
        return row([seal_, T('GODRI')], near * 2)
    if n == 11:
        base = row([g, T('ODRI')], near)
        c = Image.new('RGBA', (base.width + 12, (min(base.height + 4, 40) if small else base.height + 9))); c.alpha_composite(base, (6, 0))
        d = ImageDraw.Draw(c); water = '#2f6f68' if t == 'sumi' else '#6fa58e'
        y = base.height + (1 if small else 2)
        for i, (x0, x1) in enumerate(((0, .22), (.3, .62), (.7, 1.0), (.14, .4), (.55, .84))):
            yy = y + (0 if i < 3 else 4)
            if small and i >= 3: continue
            yy = min(yy, c.height - 2); a, b = int(x0 * (c.width - 1)), int(x1 * (c.width - 1))
            d.line([a + 2, yy, b - 2, yy], fill=water); d.point([(a, yy + 1), (a + 1, yy + 1), (b - 1, yy + 1), (b, yy + 1)], fill=water)
        return c
    if n == 12: return row([g, text('ODRI', 'serifa', H, max(5, w - 2), fg, gap + 1)], near)

NAMES = {1: 'A: G colorido + ODRI redondo', 2: 'B: GODRI de koi, cores', 3: 'C: G de uma cor + GODRI', 4: 'D: G de uma cor + ODRI',
         5: 'E: GODRI de koi, uma cor', 6: 'ODRI em bloco', 7: 'ODRI chanfrado', 8: 'ODRI com manchas de koi',
         9: 'Empilhada', 10: 'Selo vermelho', 11: 'Ondas do lago', 12: 'ODRI serifado'}
MONO = (3, 4, 5)
def font(n): return ImageFont.truetype('bahnschrift.ttf', n)
rows = []
for n, name in NAMES.items():
    cells = []
    for color in (('vermelho', 'tinta') if n in MONO else ('cor',)):
        for t in ('sumi', 'washi'):
            for small in (False, True):
                img = lockup(n, color, t, small)
                if small:
                    assert img.height <= 40, (n, img.height)
                    c = Image.new('RGBA', (img.width, 40)); c.alpha_composite(img, (0, (40 - img.height) // 2)); img = c
                k = 1 if small else 6
                stem_ = f'{n:02d}-{color}-{t}-' + ('40px' if small else 'grande')
                scale(img, k).save(os.path.join(HERE, stem_ + '.png'))
                open(os.path.join(HERE, stem_ + '.svg'), 'w', encoding='utf-8').write(pix_svg(img).replace(f'width="{img.width*8}" height="{img.height*8}"', f'width="{img.width*k}" height="{img.height*k}"'))
                if color != 'tinta': cells.append((t, small, img))
    r = Image.new('RGB', (1960, 300), '#777777'); dr = ImageDraw.Draw(r)
    for t, small, img in cells:
        x0 = 0 if t == 'sumi' else 980; bg, fg = THEMES[t]
        if not small:
            dr.rectangle([x0, 0, x0 + 979, 297], fill=bg)
            dr.text((x0 + 20, 8), f'{n}. {name}', font=font(24), fill=fg)
            k = 2 if n == 9 else 3
            z = scale(img, k); assert z.width <= 800 and z.height <= 260, (n, z.size)
            r.paste(z, (x0 + 20 + (760 - z.width) // 2, 38 + (256 - z.height) // 2), z)
        else:
            r.paste(img, (x0 + 955 - img.width, 250), img)
    rows.append(r)
for i in (0, 1):
    al = Image.new('RGB', (1960, 1800), '#777777')
    for j, r in enumerate(rows[i*6:i*6+6]): al.paste(r, (0, 300*j))
    al.save(os.path.join(HERE, f'todas-{i+1}.png'))
for S in (64, 40):
    for mc in (None, RED):
        ls = [gmark(S)] + [koiletter(S, c) for c in 'ODRI']
        if mc: ls = [mono(i, mc) for i in ls]
        im = row(ls, 2 if S == 40 else 3)
        n = cv2.connectedComponents((np.array(im)[:, :, 3] > 0).astype(np.uint8), connectivity=8)[0] - 1
        print('componentes GODRI', S, 'mono' if mc else 'cor', n, '(esperado 10)', 'h', im.height)
for k, v in sorted(LOG.items(), key=str): print(k, 'vao', v[0], '(dx,dy,aparado,total)', v[1])
