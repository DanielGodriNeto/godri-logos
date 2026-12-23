# -*- coding: utf-8 -*-
"""Gera as 5 propostas. Rodar: python -B build.py"""
import io, math, os, sys
import numpy as np, cv2, cairosvg
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.abspath(__file__))
GODRI_DIR = os.environ.get('GODRI_DIR') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'godri')
sys.path.insert(0, os.path.join(GODRI_DIR, 'assets', 'icons', 'koi-g', 'v2'))
import engine as E, scenes as SC
from directions import A

SUMI, WASHI, INK = '#0e1116', '#f4efe3', '#1f2328'
RED, RED_D, WHITE, CREAM, GOLD, GOLD_D = '#d8452b', '#a52e22', '#fbf6ea', '#e9e1cf', '#e6b547', '#b8842f'
THEMES = {'sumi': (SUMI, '#e8e3d8'), 'washi': (WASHI, INK)}

# ---------------------------------------------------------------- peixes (geometria original)
def fishes(S):
    cx, cfg = E.Ctx(S), SC.cfg_for(S)
    out = []
    for sp in A['fish']:
        sp = dict(sp); sp['path'] = sp['path'](S) if callable(sp['path']) else sp['path']
        out.append(SC.build_fish(cx, S, cfg, sp))
    return cfg, out  # [ouro, kohaku]

def pixel_fish(S):
    """Os mesmos pixels do icone, sem o lago."""
    cfg, fs = fishes(S)
    cv = E.__dict__.get('Canvas', SC.__dict__.get('Canvas'))(S) if False else SC.Canvas(S)
    for F in fs:
        SC.paint_fish(cv, F, cfg, A['kinds'][F['spec']['kind']], 1, F['spec']['kind'])
    img = Image.new('RGBA', (S, S))
    for y in range(S):
        for x in range(S):
            if cv.px[y][x]:
                img.putpixel((x, y), E.rgb(cv.px[y][x]) + (255,))
    return img

# ---------------------------------------------------------------- vetor
V = 1024
_, (GO, KO) = fishes(V)
def arr(m): return (np.array(m) > 127).astype(np.uint8)
def union(F, parts=('tail', 'pec', 'pel', 'body')):
    u = np.zeros((V, V), np.uint8)
    for p in parts:
        ms = list(F[p].values()) if isinstance(F[p], dict) else [F[p]]
        for m in ms: u |= arr(m)
    return u
def trace(mask, sigma=3.0):
    cs, _ = cv2.findContours(mask * 255, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    d = ''
    k = int(sigma * 3); g = np.exp(-np.arange(-k, k + 1) ** 2 / (2 * sigma ** 2)); g /= g.sum()
    for c in cs:
        if cv2.contourArea(c) < 90: continue
        p = c[:, 0, :].astype(float)
        q = np.stack([np.convolve(np.pad(p[:, i], k, mode='wrap'), g, 'valid') for i in (0, 1)], 1)
        q = cv2.approxPolyDP(q.astype(np.float32), .7, True)[:, 0, :]
        d += 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in q) + 'Z'
    return d
def path(d, fill, extra=''): return f'<path fill="{fill}" fill-rule="evenodd" {extra} d="{d}"/>'
def dil(m, r): return cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
def eyes(F, r, col, t=.105):
    i = int(F['spec'].get('eye_t', t) * F['n'])
    return ''.join(f'<circle cx="{(F["pts"][i][0] + F["N"][i][0]*s*F["wid"][i]*.6)*V:.1f}" cy="{(F["pts"][i][1] + F["N"][i][1]*s*F["wid"][i]*.6)*V:.1f}" r="{r}" fill="{col}"/>' for s in (1, -1))
def rays(F, col, w):
    bx, by = F['tail_base']; o = ''
    for v in (-.3, 0, .3):
        x, y = F['tail_pt'](.82, v * F['spec']['tail'].get('sp', 1))
        x0, y0 = F['tail_pt'](.25, v * .25)
        o += f'<path stroke="{col}" stroke-width="{w}" stroke-linecap="round" fill="none" d="M{x0*V:.1f} {y0*V:.1f}L{x*V:.1f} {y*V:.1f}"/>'
    return o

def mark_flat(ol, olw=14):
    """Cor chapada, contorno de tinta, sombra em um tom."""
    o = ''
    for F, body, patch, shade, fin in ((GO, GOLD, None, GOLD_D, '#f7d26b'), (KO, WHITE, RED, '#cfc8b8', CREAM)):
        U, B = union(F), arr(F['body'])
        o += path(trace(dil(U, olw)), ol) + path(trace(U), fin) + rays(F, shade, 9)
        o += path(trace(dil(B, 7) & U), ol if F is KO else GOLD_D) + path(trace(B), body)
        if patch: o += path(trace(arr(F['patch'])), patch)
        M = np.float32([[1, 0, -16], [0, 1, -20]])
        o += path(trace(B & (1 - cv2.warpAffine(B, M, (V, V)))), '#000', 'opacity="0.16"')
        o += eyes(F, 12 if F is KO else 9, INK)
    return o

def mark_mono(col, hole):
    """Uma cor. As manchas e os olhos sao recortes: o kohaku continua reconhecivel."""
    o = ''
    for F in (GO, KO):
        U = union(F)
        o += path(trace(dil(U, 16)), hole) + path(trace(U), col)
        if F is KO:
            o += path(trace(cv2.erode(arr(F['patch']), np.ones((13, 13), np.uint8))), hole)
        o += rays(F, hole, 10) + eyes(F, 14 if F is KO else 10, hole)
    return o

def mark_small(body, patch, gold, size, ol=None):
    """16/32 px: mesmo desenho, mais gordo e sem detalhe."""
    g = 30 if size == 16 else 14
    o = ''
    UG, UK = dil(union(GO, ('tail', 'body', 'pec')), g), dil(union(KO), g)
    if ol: o += path(trace(dil(UG | UK, 52 if size == 16 else 34)), ol)
    o += path(trace(UK), body) + path(trace(UG), gold)
    if patch:
        P = arr(KO['patch'])
        o += path(trace(dil(P, 10) & UK), patch)
    return o

# ---------------------------------------------------------------- letras (desenhadas, sem fonte)
def arcp(cx, cy, rx, ry, a0, a1, n=80):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
def line(a, b, n=40): return [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)]
# altura 100, linha central dos tracos: (largura, [tracos])
GLY = {
 'G': (84, [arcp(42, 50, 42, 50, -42, -360), line((84, 50), (48, 50))]),
 'O': (84, [arcp(42, 50, 42, 50, -90, 270)]),
 'D': (76, [line((0, 0), (0, 100)), line((0, 0), (30, 0)) + arcp(30, 50, 46, 50, -90, 90) + line((30, 100), (0, 100))]),
 'R': (68, [line((0, 100), (0, 0)), line((0, 0), (40, 0)) + arcp(40, 27, 27, 27, -90, 90) + line((40, 54), (0, 54)), line((34, 54), (68, 100))]),
 'I': (0, [line((0, 0), (0, 100))]),
}
def word(text, col, weight, gap, taper=0.0, x0=0):
    """Cada traco vira poligono preenchido + pontas redondas. taper>0 afina como o corpo da koi."""
    K = 8; x = 0; pad = weight
    total = sum(GLY[c][0] + gap for c in text) - gap
    m = np.zeros((int((100 + 2*pad) * K), int((total + 2*pad) * K)), np.uint8)
    for ch in text:
        w, strokes = GLY[ch]
        for st in strokes:
            p = np.array(st, float) + (x + pad, pad)
            seg = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
            keep = np.r_[True, np.diff(seg) > 1e-6]; p, seg = p[keep], seg[keep]
            t = seg / seg[-1]
            closed = np.allclose(p[0], p[-1], atol=.1)
            half = weight / 2 * (np.ones_like(t) if closed else (1 - taper * t ** 1.5))
            for i in range(len(p) - 1):
                d = p[i+1] - p[i]; n = np.array([-d[1], d[0]]) / np.linalg.norm(d)
                q = np.array([p[i] + n*half[i], p[i+1] + n*half[i+1], p[i+1] - n*half[i+1], p[i] - n*half[i]])
                cv2.fillConvexPoly(m, (q * K).astype(np.int32), 1)
            for i in range(len(p)):
                cv2.circle(m, (int(p[i][0]*K), int(p[i][1]*K)), int(half[i]*K), 1, -1)
        x += w + gap
    return f'<g transform="translate({x0 - pad} {-pad}) scale({1/K})"><path fill="{col}" fill-rule="evenodd" d="{trace(m, 2.0)}"/></g>', total

# ---------------------------------------------------------------- pixel: letras
PIX = {  # 9 linhas
 'G': ['..#####.', '.##...##', '##......', '##......', '##..####', '##....##', '##....##', '.##...##', '..#####.'],
 'O': ['..####..', '.##..##.', '##....##', '##....##', '##....##', '##....##', '##....##', '.##..##.', '..####..'],
 'D': ['######..', '##...##.', '##....##', '##....##', '##....##', '##....##', '##....##', '##...##.', '######..'],
 'R': ['######.', '##...##', '##...##', '##...##', '######.', '##.##..', '##..##.', '##..##.', '##...##'],
 'I': ['##', '##', '##', '##', '##', '##', '##', '##', '##'],
}
SLIM = {  # 1 bit condensada, 13 linhas
 'G': ['.#####', '##...#'] + ['##....'] * 3 + ['##....', '##.###', '##...#'] + ['##...#'] * 3 + ['##...#', '.#####'],
 'O': ['.####.'] + ['##..##'] * 11 + ['.####.'],
 'D': ['#####.'] + ['##..##'] * 11 + ['#####.'],
 'R': ['#####.'] + ['##..##'] * 5 + ['#####.'] + ['####..', '##.#..', '##.##.', '##.##.', '##..##', '##..##'],
 'I': ['##'] * 13,
}
def pword(font, text, col, gap=2):
    h = len(font['G']); W = sum(len(font[c][0]) for c in text) + gap * (len(text) - 1)
    img = Image.new('RGBA', (W, h)); x = 0
    for c in text:
        for y, row in enumerate(font[c]):
            for i, ch in enumerate(row):
                if ch == '#': img.putpixel((x + i, y), E.rgb(col) + (255,))
        x += len(font[c][0]) + gap
    return img
def grid(rows, pal):
    img = Image.new('RGBA', (len(rows[0]), len(rows)))
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c in pal: img.putpixel((x, y), E.rgb(pal[c]) + (255,))
    return img
# 16 px desenhado a mao: corpo em C com cauda no alto, peixe dourado como barra do G
G16 = ['................', '......wwww.ww...', '....wwwwwwwww...', '...wwww....ww...', '..rrw...........', '..rr............',
       '.www............', '.rrw....g.......', '.rrw...ggggg..g.', '.www..gkgggggggg', '..ww...ggggg..g.', '..wwr.......rr..',
       '...rrw.....rrr..', '....rrwwrrrwww..', '......wrrrww....', '................']

def outline(img, col):
    a = np.array(img.getchannel('A')) > 0
    a = np.pad(a, 1); ring = (cv2.dilate(a.astype(np.uint8), np.array([[0,1,0],[1,1,1],[0,1,0]], np.uint8)) > 0) & ~a
    out = Image.new('RGBA', (img.width + 2, img.height + 2)); out.paste(img, (1, 1))
    out.paste(Image.new('RGBA', out.size, E.rgb(col) + (255,)), (0, 0), Image.fromarray(ring.astype(np.uint8) * 255))
    return out

def one_bit(S, col, hole):
    def down(m): return cv2.resize(m[int(VB[1]):int(VB[1]+VB[2]), int(VB[0]):int(VB[0]+VB[2])].astype(np.float32), (S, S), interpolation=cv2.INTER_AREA)
    UG, UK = union(GO, ('tail', 'pec', 'body')), union(KO)
    P = cv2.erode(arr(KO['patch']), np.ones((9, 9), np.uint8))
    a = (down(UK) > .42) | (down(UG) > .42)
    a &= ~(down(P) > .6)
    for F in (GO, KO):
        i = int(F['spec'].get('eye_t', .105) * F['n'])
        x = (F['pts'][i][0]*V - VB[0]) / VB[2] * S; y = (F['pts'][i][1]*V - VB[1]) / VB[2] * S
        a[int(y), int(x)] = False
    img = Image.new('RGBA', (S, S)); img.paste(Image.new('RGBA', (S, S), E.rgb(col) + (255,)), (0, 0), Image.fromarray(a.astype(np.uint8)*255))
    return img

def pix_svg(img):
    o = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {img.width} {img.height}" width="{img.width*8}" height="{img.height*8}" shape-rendering="crispEdges">'
    a = img.load()
    for y in range(img.height):
        x = 0
        while x < img.width:
            p = a[x, y]; x1 = x + 1
            while x1 < img.width and a[x1, y] == p: x1 += 1
            if p[3]: o += f'<rect x="{x}" y="{y}" width="{x1-x}" height="1" fill="#{p[0]:02x}{p[1]:02x}{p[2]:02x}"/>'
            x = x1
    return o + '</svg>'
def scale(img, k): return img.resize((img.width * k, img.height * k), Image.NEAREST)
def svg(vb, body, w, h): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="{w}" height="{h}">{body}</svg>'
def raster(s, w, h):
    return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=s.encode(), output_width=w, output_height=h))).convert('RGBA')

# caixa util da marca vetorial
_u = dil(union(GO) | union(KO), 18); _ys, _xs = np.nonzero(_u)
BX = (_xs.min() + _xs.max()) / 2; BY = (_ys.min() + _ys.max()) / 2
SIDE = max(np.ptp(_xs), np.ptp(_ys)) + 16
VB = (BX - SIDE / 2, BY - SIDE / 2, SIDE)
def place(body, x, y, size):
    k = size / VB[2]
    return f'<g transform="translate({x:.2f} {y:.2f}) scale({k:.5f}) translate({-VB[0]:.2f} {-VB[1]:.2f})">{body}</g>'

# ---------------------------------------------------------------- propostas
# cada uma devolve dict: mark(theme, size)->(svg, img) ; logo(theme)->(svg, img)
def vec(s, w, h): return (s, raster(s, w, h))
def px(img, k): return (pix_svg(img), scale(img, k))

_p64 = pixel_fish(64); BOX = _p64.getbbox()
def p1_mark(t, size):
    ol = '#05070a' if t == 'sumi' else '#12302f'
    if size == 16: return px(outline(grid(G16, {'w': WHITE, 'r': RED, 'g': GOLD, 'k': INK}), ol).crop((1, 1, 17, 17)), 1)
    if size < 256: return px(pixel_fish(size), 1)
    return px(_p64, 4)
def p1_logo(t):
    fg = THEMES[t][1]; m = _p64.crop(BOX)
    w = scale(pword(PIX, 'GODRI', fg), 3)  # letra = 27 px na grade de 64
    w = outline(w, RED_D if t == 'sumi' else CREAM)
    c = Image.new('RGBA', (m.width + 8 + w.width, m.height))
    c.alpha_composite(m, (0, 0)); c.alpha_composite(w, (m.width + 8, (m.height - w.height) // 2))
    return px(c, 4)

def seal(size, inner):
    return f'<rect x="0" y="0" width="{size}" height="{size}" rx="{size*.14}" fill="{RED}"/>' + place(inner, size * .09, size * .09, size * .82)
def p2_mark(t, size):
    inner = mark_mono(WHITE, RED) if size > 48 else mark_small(WHITE, None, WHITE, size)
    return vec(svg('0 0 256 256', seal(256, inner), 256, 256), size, size)
def p2_logo(t):
    fg = THEMES[t][1]; w, wd = word('GODRI', fg, 24, 46)
    W = 180 + 60 + wd + 20
    s = svg(f'0 0 {W} 180', seal(180, mark_mono(WHITE, RED)) + f'<g transform="translate(240 40)">{w}</g>', int(W * 2), 360)
    return vec(s, int(W * 2), 360)

def p3_mark(t, size):
    ol = '#05070a' if t == 'sumi' else INK
    body = mark_flat(ol) if size > 48 else mark_flat(ol, 22) if size == 48 else \
        mark_small(WHITE, RED, GOLD, size, None if t == 'sumi' else INK)
    return vec(svg(f'{VB[0]} {VB[1]} {VB[2]} {VB[2]}', body, 256, 256), size, size)
def p3_logo(t):
    fg = THEMES[t][1]; ol = '#05070a' if t == 'sumi' else INK
    w, wd = word('GODRI', fg, 9, 66)
    W = int(230 + wd * .9 + 20)
    body = place(mark_flat(ol), 0, 0, 190) + f'<g transform="translate(226 50) scale(.9)">{w}</g>'
    return vec(svg(f'0 0 {W} 190', body, W * 2, 380), W * 2, 380)

def p4_mark(t, size):
    """Disco sol: a koi dentro de um circulo liso (escuro no washi, claro no sumi)."""
    disc = WASHI if t == 'sumi' else SUMI; ol = INK
    body = mark_flat(ol) if size > 48 else mark_small(WHITE, RED, GOLD, size, INK if t == 'sumi' else None)
    s = svg('0 0 256 256', f'<circle cx="128" cy="128" r="128" fill="{disc}"/>' + place(body, 30, 30, 196), 256, 256)
    return vec(s, size, size)

def p4_logo(t):
    """A marca E o G: GODRI sem repetir a letra."""
    fg = THEMES[t][1]; ol = '#05070a' if t == 'sumi' else INK
    w, wd = word('ODRI', fg, 27, 46, taper=0)
    W = int(190 + 40 + wd + 24)
    body = place(mark_flat(ol, 18), 0, 0, 190) + f'<g transform="translate(222 26) scale(1.38)"></g>' \
        + f'<g transform="translate(222 33) scale(1.24)">{w}</g>'
    W = int(222 + wd * 1.24 + 22)
    s = svg(f'0 0 {W} 190', body, W * 2, 380)
    return vec(s, W * 2, 380)

def p5_mark(t, size):
    col = RED
    if size == 16: img = grid(G16, {'w': RED, 'r': RED, 'g': THEMES[t][1]}); return px(img, 1)
    base = {32: 32, 48: 48, 256: 64}[size]
    img = one_bit(base, col, None)
    return px(img, size // base)
def p5_logo(t):
    fg = THEMES[t][1]; m = one_bit(64, RED, None); m = m.crop(m.getbbox())
    w = scale(pword(SLIM, 'GODRI', fg, 2), 3)
    c = Image.new('RGBA', (m.width + 9 + w.width, max(m.height, w.height)))
    c.alpha_composite(m, (0, 0)); c.alpha_composite(w, (m.width + 9, (m.height - w.height) // 2))
    return px(c, 5)

PROPS = [('Koi solta (pixel)', p1_mark, p1_logo), ('Selo hanko (vetor)', p2_mark, p2_logo), ('Tinta lisa (vetor)', p3_mark, p3_logo),
         ('Disco e corrente (vetor)', p4_mark, p4_logo), ('1 bit vermelho (pixel)', p5_mark, p5_logo)]

def font(n): return ImageFont.truetype('bahnschrift.ttf', n)
def fit(img, w, h):
    k = min(w / img.width, h / img.height)
    if k >= 1: return img
    return img.resize((int(img.width * k), int(img.height * k)), Image.LANCZOS)

boards = []
for n, (name, mk, lg) in enumerate(PROPS, 1):
    d = os.path.join(ROOT, f'p{n}')
    board = Image.new('RGB', (1600, 1000), '#777777'); dr = ImageDraw.Draw(board)
    for col, t in enumerate(('sumi', 'washi')):
        bg, fg = THEMES[t]; x0 = col * 800
        dr.rectangle([x0, 0, x0 + 799, 999], fill=bg)
        dr.text((x0 + 32, 24), f'{n}. {name} / {t.title()}', font=font(30), fill=fg)
        x = x0 + 40
        for size in (256, 48, 32, 16):
            s, img = mk(t, size)
            assert img.size == (size, size), (n, size, img.size)
            y = 90 + 256 - size
            board.paste(img, (x, y), img); dr.text((x, 356), f'{size}', font=font(20), fill=fg)
            if size != 256:  # ampliado sem suavizar, so para conferir
                z = scale(img, 96 // size); board.paste(z, (x0 + 330 + {48: 0, 32: 130, 16: 260}[size], 90), z)
            open(os.path.join(d, f'G-{size}-{t}.svg'), 'w', encoding='utf-8').write(s)
            img.save(os.path.join(d, f'G-{size}-{t}.png'))
            x += size + 44
        s, img = lg(t)
        open(os.path.join(d, f'logotipo-{t}.svg'), 'w', encoding='utf-8').write(s); img.save(os.path.join(d, f'logotipo-{t}.png'))
        a = fit(img, 720, 420); board.paste(a, (x0 + (800 - a.width) // 2, 420 + (420 - a.height) // 2), a)
        b = img.resize((int(img.width * 40 / img.height), 40), Image.LANCZOS)
        board.paste(b, (x0 + 40, 900), b); dr.text((x0 + 40, 960), 'logotipo a 40 px de altura', font=font(18), fill=fg)
    board.save(os.path.join(ROOT, 'pranchas', f'p{n}.png')); boards.append(board)
al = Image.new('RGB', (1600, 2500), '#777777')
for i, b in enumerate(boards):
    al.paste(b.resize((800, 500), Image.LANCZOS), ((i % 2) * 800, (i // 2) * 500))
al = al.crop((0, 0, 1600, 1500))
al.save(os.path.join(ROOT, 'pranchas', 'todas.png'))
print('ok')
