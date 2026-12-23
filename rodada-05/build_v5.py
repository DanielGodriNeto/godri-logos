# -*- coding: utf-8 -*-
"""GODRI de koi, pixel art. Cada peixe = caminho (focinho -> ponta da cauda) + perfil. python -B build_v5.py"""
import os, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
def rgb(h): return tuple(int(h[i:i+2], 16) for i in (1, 3, 5))

# corpo: (base, luz, sombra, borda)
WHITE = ('#e8e3d8', '#fbf7ec', '#aeb4b1', '#5d6b6c')
GOLD  = ('#e6b23f', '#f8d468', '#b8842c', '#6e4c18')
RED   = ('#d9452b', '#ee6a43', '#a92f20', '#661a14')
INK   = ('#39414d', '#596272', '#272d37', '#12161d')
KINDS = {  # corpo, manchas [(paleta, s, d, raio_s, raio_d)], barbatana
 'kohaku': (WHITE, [(RED,.13,0,.09,.8),(.0 or RED,.39,.35,.12,.9),(RED,.66,-.25,.11,.9)], WHITE),
 'tancho': (WHITE, [(RED,.13,0,.08,.62)], WHITE),
 'sanke':  (WHITE, [(RED,.15,-.2,.10,.8),(RED,.47,.2,.15,.95),(INK,.33,-.55,.05,.5),(INK,.66,.4,.05,.5)], WHITE),
 'ogon':   (GOLD,  [], GOLD),
 'beni':   (RED,   [(WHITE,.40,-.3,.09,.8),(WHITE,.68,.3,.07,.8)], RED),
}

def spline(pts, step=.2):
    p = [np.array(q, float) for q in pts]
    if len(p) == 2: p = [p[0], (p[0]+p[1])/2, p[1]]
    p = [2*p[0]-p[1]] + p + [2*p[-1]-p[-2]]
    out = []
    for i in range(1, len(p)-2):
        a, b, c, d = p[i-1:i+3]
        for t in np.linspace(0, 1, 200, endpoint=False):
            out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    out.append(p[-2]); out = np.array(out)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(out, axis=0).T))])
    u = np.arange(0, s[-1], step)
    return np.stack([np.interp(u, s, out[:, 0]), np.interp(u, s, out[:, 1])], 1), u

def fish(shape, path, W, kind, tail=.22, flow=1.0, flip=1):
    """Rasteriza um koi. path[0] = focinho, path[-1] = fim da cauda. Devolve (rgba, mascara, detalhe)."""
    P, S = spline(path); L = S[-1]; H, Wd = shape
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    m = int(W*1.6)+2
    x0, y0 = np.maximum((P.min(0)-m).astype(int), 0); x1, y1 = np.minimum((P.max(0)+m).astype(int), [Wd, H])
    yy, xx = np.mgrid[y0:y1, x0:x1]; Q = np.stack([xx+.5, yy+.5], -1).reshape(-1, 2)
    idx = np.concatenate([((Q[i:i+4000, None, :]-P[None])**2).sum(2).argmin(1) for i in range(0, len(Q), 4000)])
    D = Q - P[idx]; t = T[idx]
    along = (D*t).sum(1); d = (D[:, 0]*-t[:, 1] + D[:, 1]*t[:, 0])
    s = S[idx]; ok = np.abs(along) < .75
    Lt = float(np.clip(L*tail, W*1.05, W*2.3)); Lb = L - Lt; u = s/Lb; R = W/2
    full = float(np.clip((L/W-6)/6, 0, 1))  # peixe comprido engrossa o meio para nao virar macarrao
    hw = R*np.interp(u, [0,.04,.10,.19,.34,.5,.68,.85,1.0], np.array([.30,.66,.88,1.0,1.0,.88,.64,.40,.27]) + full*np.array([0,0,0,0,0,.12,.28,.28,.12]))
    body = ok & (s <= Lb) & (np.abs(d) <= hw)
    # cauda: leque que abre, com fenda
    v = np.clip((s-Lb)/Lt, 0, 1)
    ped = .27 + full*.12
    spread = R*(ped + (.98*flow)*v**.75)
    notch = R*1.5*flow*np.clip(v-.45, 0, 1)
    tailm = ok & (s > Lb) & (np.abs(d) <= spread) & (np.abs(d) >= notch*.72)
    # peitorais e pelvicas, varridas para tras
    fins = np.zeros(len(Q), bool)
    for u0, ln, ext in ((.22, .24*flow, .78*flow), (.56, .13*flow, .42*flow)):
        q = (u-u0)/ln
        out = R*ext*np.interp(q, [0,.25,.75,1.0,1.25], [0,.45,1.0,.75,0])
        inner = hw + R*ext*np.interp(q, [0,.7,1.0,1.25], [-.3,-.2,.25,1])
        fins |= ok & (q > 0) & (q < 1.25) & (np.abs(d) > hw) & (np.abs(d) <= hw+out) & (np.abs(d) >= np.minimum(inner, hw+out))
    mask = body | tailm | fins
    pal, patches, finpal = KINDS[kind]
    col = np.zeros((len(Q), 3), np.uint8); det = np.zeros(len(Q), bool)
    rel = d/np.maximum(hw, .5)
    # luz vem de cima/esquerda
    nx, ny = -t[:, 1], t[:, 0]; lit = -(nx*.5+ny*.85)*np.sign(d)*np.abs(rel)
    def paint(sel, p):
        col[sel] = rgb(p[0]); col[sel & (lit > .38)] = rgb(p[1]); col[sel & (lit < -.38)] = rgb(p[2])
    paint(body, pal)
    for pp, ps, pd, rs, rd in patches:
        wob = 1 + .18*np.sin(s*.9 + rel*4)
        sel = body & (((u-ps)/rs)**2 + ((rel-pd*flip)/rd)**2 < wob)
        paint(sel, pp); det |= sel & (np.abs(d) < hw-1.7)
    col[tailm | fins] = rgb(finpal[0])
    rays = (tailm & (np.abs(np.mod(d/np.maximum(spread, 1)*2.5, 1)-.5) < .13) & (v > .25)) | (fins & (np.mod(np.abs(d)-s*.5, 3) < 1))
    col[rays] = rgb(finpal[2])
    gill = body & (np.abs(u - (.19 - .05*rel**2)) < .7/Lb) & (np.abs(rel) < .85)
    ridge = body & (u > .34) & (u < .74) & (np.abs(d) < .7) & (np.mod(s, 4) < 2.6)
    col[gill | ridge] = (col[gill | ridge]*.74).astype(np.uint8)
    det |= (gill & (np.abs(d) < hw-1.7)) | (ridge if W >= 14 else False)
    def grid(a): return a.reshape(yy.shape)
    M = np.zeros((H, Wd), bool); M[y0:y1, x0:x1] = grid(mask)
    img = np.zeros((H, Wd, 4), np.uint8); sub = img[y0:y1, x0:x1]
    sub[..., :3] = col.reshape(*yy.shape, 3); sub[..., 3] = grid(mask)*255
    Dt = np.zeros_like(M); Dt[y0:y1, x0:x1] = grid(det)
    edge = M & ~(cv2.erode(M.astype(np.uint8), np.array([[0,1,0],[1,1,1],[0,1,0]], np.uint8)) > 0)
    inb = np.zeros_like(M); inb[y0:y1, x0:x1] = grid(body)
    img[edge & inb, :3] = rgb(pal[3]); img[edge & ~inb, :3] = rgb(finpal[2])
    # olhos e barbilhoes
    def at(sv, dv):
        i = min(int(sv/.2), len(P)-1); n = np.array([-T[i, 1], T[i, 0]]); return P[i] + n*dv
    e = 3 if W >= 19 else 2
    for sd in (-1, 1):
        c = at(Lb*.095, sd*R*.50); ex, ey = int(round(c[0]-e/2)), int(round(c[1]-e/2))
        if 0 <= ex < Wd-e and 0 <= ey < H-e:
            img[ey:ey+e, ex:ex+e] = rgb('#11151c')+(255,); img[ey, ex, :3] = rgb('#ffffff'); M[ey:ey+e, ex:ex+e] = True; Dt[ey:ey+e, ex:ex+e] = True
        a = at(Lb*.015, sd*R*.34); b = at(0, sd*R*.56) - T[0]*R*.2; c2 = at(Lb*.025, sd*R*.76) - T[0]*R*.14
        lm = np.zeros((H, Wd), np.uint8)
        cv2.polylines(lm, [np.round(np.array([a, b, c2])-.5).astype(np.int32)], False, 1, 1, cv2.LINE_8)
        new = (lm > 0) & ~M
        img[new] = rgb(finpal[2])+(255,); M |= new
    return img, M, Dt

# ---------------------------------------------------------------- tracos
def arc(cx, cy, rx, ry, a0, a1, n=24):
    return [(cx+rx*math.cos(math.radians(a)), cy-ry*math.sin(math.radians(a))) for a in np.linspace(a0, a1, n)]

def cut(pts, lens, gap, wob=0.0, phase=0):
    """Reparte um traco em len(lens) peixes (pesos) com agua entre eles. Cada um vai do focinho a cauda."""
    P, S = spline(pts, .5); L = S[-1]; n = len(lens)
    unit = (L - gap*(n-1))/sum(lens); out = []; a = 0
    for k, w in enumerate(lens):
        ln = w*unit; u = np.linspace(a, a+ln, 12)
        x = np.interp(u, S, P[:, 0]); y = np.interp(u, S, P[:, 1])
        tx, ty = np.gradient(x), np.gradient(y); h = np.hypot(tx, ty)
        off = wob*np.sin(np.linspace(0, 2*math.pi, 12))*(1 if (k+phase) % 2 else -1)
        out.append(list(zip(x - ty/h*off, y + tx/h*off))); a += ln+gap
    return out

def word(style):
    """[(letra, [(caminho, W, especie, kw)])], altura da caixa."""
    res = []
    if style == 1:   # dez koi grandes
        W, H, g = 23, 180, 12
        def F(p, k, w=W, **kw): return (p, w, k, kw)
        G = [F([(141,118),(131,150),(104,174),(68,181),(33,169),(9,138),(0,92),(8,48),(32,15),(68,0),(103,3),(140,20)], 'kohaku', 30, tail=.15),
             F([(62,85),(90,80),(122,89),(156,83)], 'ogon', 21, tail=.27)]
        O = [F(arc(64,90,62,90, 62, 62+164), 'kohaku'), F(arc(64,90,62,90, 242, 242+164), 'sanke')]
        D = [F([(2,0),(-2,60),(3,120),(0,180)], 'ogon', tail=.2),
             F([(28,2),(70,4),(103,30),(115,90),(103,150),(70,176),(28,179)], 'kohaku', 24)]
        R = [F([(2,0),(-2,60),(3,120),(0,180)], 'tancho', tail=.2),
             F([(28,3),(70,3),(100,19),(108,48),(94,75),(64,88),(28,88)], 'beni', 24),
             F([(108,181),(91,162),(68,144),(44,121)], 'ogon', 22, tail=.28, flip=-1)]
        I = [F([(0,0),(4,55),(-4,120),(1,180)], 'sanke', 25, tail=.21)]
        for l, f in zip('GODRI', (G, O, D, R, I)): res.append((l, f))
        return res, H, 64
    if style == 2:   # cardume: muitos koi pequenos
        W, H, g = 16, 190, 16
        cyc = ['kohaku','ogon','tancho','beni','sanke']; c = [0]
        def S(pts, n, w=W, wob=2.0, kinds=None):
            out = []
            for i, p in enumerate(cut(pts, [1]*n, g, wob)):
                out.append((p, w, kinds[i] if kinds else cyc[c[0] % 5], dict(tail=.24))); c[0] += 1
            return out
        G = S(arc(80,95,80,95, 36, 342, 60)[::-1], 6) + S([(80,101),(118,97),(168,100)], 1, 17, 0, ['ogon'])
        O = S(arc(70,95,68,95, 90, 450-15, 60), 6)
        D = S([(0,0),(0,95),(0,190)], 3) + S([(27,1),(72,5),(106,36),(120,95),(106,154),(72,185),(27,189)], 4)
        R = S([(0,0),(0,95),(0,190)], 3) + S([(27,1),(72,2),(104,22),(110,50),(96,78),(66,93),(27,94)], 3, wob=1) + S([(38,118),(72,152),(108,190)], 1, 15, 1)
        I = S([(0,0),(0,95),(0,190)], 3)
        for l, f in zip('GODRI', (G, O, D, R, I)): res.append((l, f))
        return res, H, 62
    # 3: koi borboleta (veu longo), tamanho medio, lago
    W, H, g = 17, 180, 17
    def S(pts, kinds, lens=None, w=W, wob=3.0, ph=0):
        return [(p, w, k, dict(tail=.34, flow=1.28, flip=1 if i % 2 else -1)) for i, (p, k) in enumerate(zip(cut(pts, lens or [1]*len(kinds), g, wob, ph), kinds))]
    G = S(arc(76,90,76,90, 40, 340, 60)[::-1][::1], ['kohaku','ogon','kohaku'], wob=1.5) if False else \
        S(arc(76,90,76,90, -20, -322, 60), ['kohaku','tancho','kohaku'], wob=1.5) + S([(72,95),(114,90),(162,94)], ['ogon'], w=19, wob=2)
    O = S(arc(68,90,66,90, 100, 460-16, 60), ['sanke','kohaku','ogon','tancho'], wob=1)
    D = S([(0,0),(0,180)], ['beni','kohaku']) + S([(31,1),(72,5),(104,34),(116,90),(104,146),(72,175),(31,179)], ['ogon','sanke','tancho'], wob=1)
    R = S([(0,0),(0,180)], ['kohaku','ogon'], ph=1) + S([(31,1),(72,2),(102,20),(108,47),(94,74),(65,88),(31,89)], ['beni','kohaku'], wob=.5) + S([(40,117),(72,147),(104,180)], ['sanke'], w=16, wob=2)
    I = S([(0,0),(0,180)], ['tancho','ogon'])
    for l, f in zip('GODRI', (G, O, D, R, I)): res.append((l, f))
    return res, H, 62

def render(style):
    letters, H, sp = word(style); PAD = 34
    placed = []; x = PAD
    for l, fs in letters:
        pts = np.concatenate([np.array(f[0]) for f in fs]); mn, mx = pts[:, 0].min(), pts[:, 0].max()
        half = {1: 14, 2: 10, 3: 12}[style]
        for p, w, k, kw in fs:
            placed.append((l, [(px - mn + x + half, py + PAD) for px, py in p], w, k, kw))
        x += (mx-mn) + 2*half + sp - 8
    shape = (H + 2*PAD, int(x - sp + 8 + PAD))
    out = [(l, k) + fish(shape, p, w, k, **kw) for l, p, w, k, kw in placed]
    # agua entre peixes: distancia minima medida
    bad = []; mins = 999
    dts = [cv2.distanceTransform((~o[3]).astype(np.uint8), cv2.DIST_L2, 5) for o in out]
    for i in range(len(out)):
        for j in range(i):
            v = dts[i][out[j][3]].min() - 1; mins = min(mins, v)
            if v < 8: bad.append((out[i][0]+str(i), out[j][0]+str(j), round(float(v), 1)))
    print('estilo', style, 'peixes', len(out), 'vao min', round(float(mins), 1), 'abaixo de 8:', bad)
    return out, shape

def compose(out, shape, mono=None):
    a = np.zeros(shape + (4,), np.uint8)
    for l, k, img, M, det in out:
        if mono:
            a[M & ~det] = rgb(mono) + (255,)
        else: a[M] = img[M]
    return Image.fromarray(a, 'RGBA')

def crop(img, pad=8):
    b = img.getbbox(); return img.crop((b[0]-pad, b[1]-pad, b[2]+pad, b[3]+pad))

def pond(size, theme, seed=3):
    base, a, b = {'escuro': ('#10262e', '#17343c', '#24505a'), 'claro': ('#cfe3d8', '#dcece3', '#a9cabd')}[theme]
    im = Image.new('RGBA', size, rgb(base)+(255,)); d = ImageDraw.Draw(im); r = np.random.default_rng(seed)
    for _ in range(size[0]*size[1]//900):
        x, y, w = int(r.integers(size[0])), int(r.integers(size[1])), int(r.integers(4, 13))
        c = rgb(a if r.random() < .75 else b)
        d.line([x, y, x+w, y], fill=c); d.line([x+2, y+1, x+w-2, y+1], fill=c)
    return im

def svg(img, path):
    a = np.array(img); h, w = a.shape[:2]; by = {}
    for y in range(h):
        x = 0
        while x < w:
            if a[y, x, 3] == 0: x += 1; continue
            c = tuple(a[y, x, :3]); x0 = x
            while x < w and a[y, x, 3] and tuple(a[y, x, :3]) == c: x += 1
            by.setdefault('#%02x%02x%02x' % c, []).append(f'M{x0} {y}h{x-x0}v1h-{x-x0}z')
    open(path, 'w', encoding='utf-8').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w*4}" height="{h*4}" viewBox="0 0 {w} {h}" shape-rendering="crispEdges">' +
        ''.join(f'<path fill="{c}" d="{"".join(v)}"/>' for c, v in by.items()) + '</svg>')

BG = {'escuro': '#0f1217', 'claro': '#f2efe3'}
NAMES = {1: ('2-I', 'Dez koi grandes'), 2: ('2-II', 'Cardume de koi pequenos'), 3: ('2-III', 'Koi borboleta no lago')}
FILE = {1: '2-I', 2: '2-II', 3: '2-III'}
def font(n): return ImageFont.truetype('bahnschrift.ttf', n)
def up(i, k): return i.resize((i.width*k, i.height*k), Image.NEAREST)

def flat(img, theme, lake):
    bg = pond(img.size, theme) if lake else Image.new('RGBA', img.size, rgb(BG[theme])+(255,))
    bg.alpha_composite(img); return bg

blocks = []
for st, (code, name) in NAMES.items():
    out, shape = render(st)
    col = crop(compose(out, shape))
    mon = {'vermelho': crop(compose(out, shape, '#d9452b')), 'tinta-claro': crop(compose(out, shape, '#e8e3d8')), 'tinta-escuro': crop(compose(out, shape, '#1f2228'))}
    for tag, im in [('cor', col)] + [('1cor-'+k, v) for k, v in mon.items()]:
        up(im, 4).save(os.path.join(HERE, f'{FILE[st]}-{tag}.png')); svg(im, os.path.join(HERE, f'{FILE[st]}-{tag}.svg'))
    for th in ('escuro', 'claro'):
        up(flat(col, th, st == 3), 3).convert('RGB').save(os.path.join(HERE, f'{FILE[st]}-cor-{th}.png'))
    blocks.append((code, name, st, col, mon))

# prancha
CW = max(b[3].width for b in blocks)*3 + 80
rows = []
for code, name, st, col, mon in blocks:
    for th in ('escuro', 'claro'):
        big = up(flat(col, th, st == 3), 3)
        r = Image.new('RGB', (CW, big.height + 90), rgb(BG[th])); d = ImageDraw.Draw(r)
        fg = '#e8e3d8' if th == 'escuro' else '#1f2228'
        d.text((30, 14), f'{code}  {name} ({th})', font=font(40), fill=fg)
        r.paste(big, ((CW-big.width)//2, 76)); rows.append(r)
    m = Image.new('RGB', (CW, col.height*2 + 110), rgb(BG['claro'])); d = ImageDraw.Draw(m)
    d.rectangle([CW//2, 0, CW, m.height], fill=BG['escuro'])
    d.text((30, 14), f'{code}  uma cor', font=font(34), fill='#1f2228')
    for i, im in enumerate((mon['vermelho'], mon['vermelho'])):
        z = up(im, 2) if im.width*2 < CW//2-20 else im
        m.paste(z, (i*CW//2 + (CW//2-z.width)//2, 60 + (m.height-70-z.height)//2), z)
    rows.append(m)
al = Image.new('RGB', (CW, sum(r.height for r in rows)), '#777777'); y = 0
for r in rows: al.paste(r, (0, y)); y += r.height
al.save(os.path.join(HERE, 'todas.png'))
for code, name, st, col, mon in blocks:
    z = flat(col, 'escuro', st == 3); up(z, 2).save(os.path.join(HERE, f'_ver-{code}.png'))
    print(code, col.size)
