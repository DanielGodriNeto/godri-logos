# -*- coding: utf-8 -*-
"""v3 identica + vazio de fundo onde um peixe encosta no outro. Rodar: python -B build_v6.py"""
import functools, glob, os
OUT = os.path.dirname(os.path.abspath(__file__))
V3 = os.path.join(OUT, '..', 'rodada-03')
src = open(os.path.join(V3, 'build_v3.py'), encoding='utf-8').read()
src = src[:src.index('rows = []')]          # so as funcoes da v3; nada e gravado em v3
__file__ = os.path.join(V3, 'build_v3.py'); exec(src); __file__ = os.path.join(OUT, 'build_v6.py')

GAP = {64: 3, 40: 2, 24: 1}
CUTS = {}
ORPH = []
CRUMB = {64: 25, 40: 8, 24: 3}

def layer_masks(S, ch, f):
    """Mascara de cada peixe sozinho, na ordem de pintura da v3."""
    out = []
    paths = []
    if ch == 'G':
        cfg, fs = fishes(S)
        todo = [(F, A['kinds'][F['spec']['kind']], 1, F['spec']['kind']) for F in fs]
        paths = [F['spec']['path'] for F in fs]
    else:
        cfg, todo = SC.cfg_for(S), []
        z = lambda p: (.5 + (p[0] - .5) * f, .5 + (p[1] - .5) * f)
        for n, s in enumerate(LET[ch], 1):
            spec = dict(path=[z(p) for p in s['path']], W=s['W'] * f, prof=PROF, tail=dict(L=s['L'] * f, sp=1.1, bend=0.0),
                        pec=s['pec'] * f, pec_t=.22, seed=s['seed'], eye_t=.11, patches=PT if s['kind'] == 'kohaku' else [])
            paths.append(spec['path'])
            todo.append((E.build_fish(E.Ctx(S), S, cfg, spec), A['kinds'][s['kind']], n, s['kind']))
    for F, kd, n, name in todo:
        cv = SC.Canvas(S); SC.paint_fish(cv, F, cfg, kd, n, name)
        out.append(np.array([[c is not None and c != '' for c in row_] for row_ in cv.px]))
    return out, [along(p, S) for p in paths]

def along(path, S):
    """t (0 cabeca, 1 rabo) de cada pixel: ponto mais proximo do caminho do peixe."""
    p = np.array(path, float)
    cum = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    s = np.linspace(0, cum[-1], 600)
    pts = np.stack([np.interp(s, cum, p[:, 0]), np.interp(s, cum, p[:, 1])], 1) * S
    yy, xx = np.mgrid[0:S, 0:S] + .5
    d = (xx[..., None] - pts[:, 0]) ** 2 + (yy[..., None] - pts[:, 1]) ** 2
    return d.argmin(2) / 599

def erase_mask(img, fish, g, haste=False, tail_off=False):
    """Em cada encontro apaga o lado do RABO (o que esta mais adiante no proprio caminho)."""
    layers, ts = fish
    op = np.array(img)[:, :, 3] > 0
    k = np.ones((2 * g + 1, 2 * g + 1), np.uint8)
    owner = np.full(op.shape, -1)
    for i, m in enumerate(layers): owner[m] = i
    er = np.zeros_like(op)
    pts = [np.argwhere(m) for m in layers]
    for p in np.argwhere(op & (owner >= 0)):
        i = owner[tuple(p)]
        for j in range(len(layers)):
            if j == i or (haste and i == 0): continue   # haste de D/R fica inteira
            d = np.abs(pts[j] - p).max(1)          # distancia Chebyshev
            if d.min() > g: continue
            e = ((pts[j] - p) ** 2).sum(1).argmin()
            if (haste and j == 0) or ts[i][tuple(p)] > ts[j][tuple(pts[j][e])]: er[tuple(p)] = True
    if tail_off:       # no O, do corte ate a ponta do rabo sai tudo (sem toco de nadadeira)
        for i in range(len(layers)):
            cut = ts[i][er & (owner == i) & (ts[i] > .7)]
            if cut.size: er |= op & (owner == i) & (ts[i] >= cut.min())
    # lascas soltas criadas pelo corte
    n, lab, st, _ = cv2.connectedComponentsWithStats((op & ~er).astype(np.uint8), connectivity=8)
    for i in range(1, n):
        c = lab == i
        if (cv2.dilate(c.astype(np.uint8), np.ones((3, 3), np.uint8)) & er).any(): ORPH.append((op.shape[0], int(st[i, 4])))
        if st[i, 4] < CRUMB[op.shape[0]] and (cv2.dilate(c.astype(np.uint8), np.ones((3, 3), np.uint8)) & er).any(): er |= c
    return er

def apply(img, er):
    a = np.array(img); a[er] = 0
    return Image.fromarray(a, 'RGBA')

_pixel_v3, _letter_v3 = pixel_fish, letter_at

def haste_img(S, ch, f):
    one, LET[ch] = LET[ch], LET[ch][:1]
    img = _letter_v3(S, ch, f); LET[ch] = one
    return img

@functools.lru_cache(None)
def parts(S, ch):
    """(imagem v3 recortada, apagar recortado) com o mesmo recorte e escala da v3."""
    if ch == 'G':
        full, f = _pixel_v3(S), 1.0
    else:
        h = parts(S, 'G')[0].height
        b = _letter_v3(S, ch, 1.0).getbbox()
        f = h / (b[3] - b[1]); full = _letter_v3(S, ch, f)
    bb = full.getbbox()
    fish = layer_masks(S, ch, f)
    haste = ch in 'DR'
    if haste:          # devolve os pixels da haste que a curva cobria, para o vazio nao morder a haste
        st = np.array(haste_img(S, ch, f)); a = np.array(full); m = st[:, :, 3] > 0
        a[m] = st[m]; full = Image.fromarray(a, 'RGBA')
    er = erase_mask(full, fish, GAP[S], haste, ch == 'O')
    if haste: er &= ~(np.array(haste_img(S, ch, f))[:, :, 3] > 0)
    CUTS[(S, ch)] = int(er.sum())
    return full.crop(bb), er[bb[1]:bb[3], bb[0]:bb[2]]

def gmark(S): return apply(*parts(S, 'G'))
def koiletter(S, ch): return apply(*parts(S, ch))
def mono_cut(S, ch, col): return apply(mono(parts(S, ch)[0], col), parts(S, ch)[1])

# mesmas composicoes da v3; so troca o mono para "mono da v3, depois o corte"
body = src[src.index('def lockup('):src.index("NAMES = {")]
body = body.replace('if monocol: ls = [mono(i, monocol) for i in ls]', "if monocol: ls = [mono_cut(S, c, monocol) for c in 'GODRI']")
body = body.replace('mono(g, col)', "mono_cut(S, 'G', col)")
body = body.replace('g2 = gmark(S2)', 'g2 = gmark(S2)')
body = body.replace('m = mono(g, WHITE)', "m = mono_cut(S, 'G', WHITE)")
exec(body)

bad = 0; count = 0
for old in sorted(glob.glob(os.path.join(V3, '[0-9][0-9]-*.png'))):
    name = os.path.basename(old)[:-4]
    num, color, t, size = name.split('-'); small = size == '40px'
    img = lockup(int(num), color, t, small)
    if small:
        c = Image.new('RGBA', (img.width, 40)); c.alpha_composite(img, (0, (40 - img.height) // 2)); img = c
    k = 1 if small else 6
    big = scale(img, k)
    ref = Image.open(old).convert('RGBA')
    assert big.size == ref.size, (name, big.size, ref.size)
    a, b = np.array(ref), np.array(big)
    diff = (a != b).any(2) & ((a[:, :, 3] > 0) | (b[:, :, 3] > 0))
    bad += int((diff & (b[:, :, 3] > 0)).sum()); count += 1
    big.save(os.path.join(OUT, name + '.png'))
    open(os.path.join(OUT, name + '.svg'), 'w', encoding='utf-8').write(
        pix_svg(img).replace(f'width="{img.width*8}" height="{img.height*8}"', f'width="{img.width*k}" height="{img.height*k}"'))
print('arquivos', count, '| pixels diferentes da v3 que nao sao apagamento:', bad)
print('apagados (tamanho, letra):', CUTS)

def font(n): return ImageFont.truetype('bahnschrift.ttf', n)
rows = [('02-cor-sumi', 'sumi'), ('02-cor-washi', 'washi'), ('05-vermelho-sumi', 'sumi'), ('05-vermelho-washi', 'washi')]
ims = [(Image.open(os.path.join(V3, f'{n}-grande.png')).convert('RGBA'), Image.open(os.path.join(OUT, f'{n}-grande.png')).convert('RGBA'), t, n) for n, t in rows]
W = max(i[0].width for i in ims); H = max(i[0].height for i in ims)
al = Image.new('RGB', (2 * (W + 60), 4 * (H + 60)))
d = ImageDraw.Draw(al)
for r, (a, b, t, n) in enumerate(ims):
    for c, (im, lab) in enumerate(((a, 'v3'), (b, 'v6'))):
        x, y = c * (W + 60), r * (H + 60); bg, fg = THEMES[t]
        d.rectangle([x, y, x + W + 59, y + H + 59], fill=bg); d.text((x + 20, y + 10), f'{lab}  {n}', font=font(30), fill=fg)
        al.paste(im, (x + 30, y + 45), im)
    d.line([0, r * (H + 60), al.width, r * (H + 60)], fill='#777777', width=3)
d.line([W + 60, 0, W + 60, al.height], fill='#777777', width=3)
al.save(os.path.join(OUT, 'todas.png'))
print('pedacos soltos (grade, px):', sorted(set(ORPH)))
