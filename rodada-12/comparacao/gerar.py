"""Monta comparacao.html, comparacao.png, finalistas.png e decisao.md a partir das pastas de logo."""
import json
import os
import re

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
V12 = os.path.dirname(HERE)
CRITERIOS = ('Lê GODRI', '40 px', 'Originalidade', 'Navegador/koi', 'Fidelidade')
CLARO, ESCURO, VERM = '#F2EFE3', '#0F1117', '#D8452B'
TINTA, PAPEL = '#1F2328', '#E8E3D8'

# código: (notas na ordem de CRITERIOS, comentário da avaliação)
NOTAS = {
    '4D': ((5, 5, 3, 3, 5), 'A leitura mais segura. O koi fica só no G.'),
    '5E': ((3, 3, 4, 4, 5), 'O nome inteiro é koi. O D parece "I)" e o R se parte.'),
    'V4': ((2, 1, 3, 3, 5), 'Os caracteres soltos apagam o ODRI, e o katakana não forma palavra.'),
    'V6': ((4, 3, 3, 3, 5), 'Pesada e legível. O padrão é de ondas (seigaiha) e vira ruído a 40 px.'),
    'V7': ((3, 3, 4, 5, 5), 'A ligação com abas é forte, mas a logo é larga e herda o D difícil.'),
    'V9': ((3, 1, 3, 3, 5), 'Bonita grande. O fio de 1 px some no tamanho pequeno.'),
    'T1': ((5, 4, 4, 4, 3), 'Lê de primeira e tem objeto próprio, o painel que vira.'),
    'T2': ((4, 2, 3, 3, 4), 'Carregada no grande; a 40 px sobram traços soltos.'),
    'T3': ((3, 2, 2, 2, 3), 'O O pontilhado parece zero e o ODRI pesa bem menos que o G.'),
    'T4': ((5, 4, 4, 4, 3), 'Janela e terminal no mesmo desenho. A moldura custa espaço.'),
    'T5': ((3, 2, 3, 2, 2), 'O tubo duplo é fraco e a placa some no ícone.'),
    'E1': ((4, 3, 3, 3, 4), 'Os triângulos parecem entalhes ou setas.'),
    'E2': ((5, 4, 3, 3, 4), 'A mais limpa das escamas. O detalhe some a 40 px sem atrapalhar.'),
    'E3': ((4, 3, 3, 2, 3), 'O ponto lembra estêncil ou faixa de pista.'),
    'E4': ((4, 3, 3, 3, 3), 'As fiadas parecem ondas ou listras.'),
    'E5': ((3, 2, 3, 3, 3), 'Os pontos viram sujeira em cima do peixe.'),
    'A1': ((4, 3, 5, 4, 4), 'A ideia mais própria. No ícone o ODRI troca de letra.'),
    'A2': ((5, 4, 4, 4, 3), 'Clara e japonesa. O G perde a peça no ícone.'),
    'A3': ((5, 4, 3, 4, 3), 'Boa leitura; os degraus quase não aparecem.'),
    'A4': ((5, 5, 3, 5, 4), 'Diz "navegador" de primeira e aguenta 40 px. É a 4D dentro de uma aba.'),
    'A5': ((4, 4, 3, 2, 3), 'A moldura disputa com o koi e não lembra navegador.'),
    'G1': ((2, 1, 3, 3, 3), 'O fundo talhado engole as letras.'),
    'G2': ((3, 1, 3, 3, 3), 'Leve demais, principalmente no claro.'),
    'G3': ((3, 3, 4, 4, 3), 'Duas tintas funcionam; as escamas parecem rede.'),
    'G4': ((3, 1, 4, 3, 4), 'Boa assinatura de gravura; o selo não se lê pequeno.'),
    'G5': ((3, 2, 3, 3, 3), 'O grão parece arquivo em baixa resolução.'),
    'D1': ((2, 2, 3, 2, 3), 'O O vira roda e o I vira pilha.'),
    'D2': ((2, 2, 4, 2, 3), 'O O vira um disco com um boneco dentro. Discordo da nota alta de leitura dada na ideia.'),
    'D3': ((5, 5, 4, 3, 4), 'Peso de letreiro japonês. A melhor massa a 40 px.'),
    'D4': ((3, 4, 3, 3, 3), 'A cauda abre um buraco entre O e D; o I parece um foguete.'),
    'D5': ((4, 4, 3, 2, 3), 'Estêncil legível, com cara industrial.'),
    'K1': ((2, 2, 4, 4, 4), 'Carregada; o O parece dois peixes entre parênteses.'),
    'K2': ((3, 3, 4, 4, 3), 'O nome se parte em duas cores.'),
    'K3': ((3, 3, 3, 4, 4), 'A diferença entre variedades não se percebe.'),
    'K4': ((5, 5, 3, 2, 2), 'A mais legível da linha, mas quase deixa de ser koi: o G não é o da base.'),
    'K5': ((2, 2, 3, 3, 3), 'O O fica aberto e o R se desmonta.'),
}
FINALISTAS = {
    'A4': 'Navegador reconhecido de imediato, sem perder a leitura.',
    '4D': 'A referência de clareza: koi no G e nome limpo.',
    'D3': 'A mais forte pequena, com ar de letreiro japonês.',
    'T1': 'Leva o lado terminal para um objeto japonês legível.',
    'A1': 'A mais autoral: abas e cortina de loja ao mesmo tempo.',
    '5E': 'A única finalista em que o nome inteiro é koi.',
}
DEFEITOS = {
    'V4': 'Katakana sorteado: não é japonês com sentido.',
    'V7': 'O D de dois peixes pode ser lido como "I)".',
    'V9': 'O D de dois peixes pode ser lido como "I)". Fio de 1 px some a 40 px.',
    '5E': 'O D de dois peixes pode ser lido como "I)"; o R parece fragmentado.',
    'T2': 'Corrigido: agora toda coluna escreve ゴドリ. A 40 px o katakana continua sumindo.',
    'T3': 'O "O" pontilhado se confunde com zero.',
    'A1': 'O desenho de 40 px não é o mesmo do grande.',
    'A2': 'O G de 40 px perde a peça.',
    'D1': 'Letras O e I difíceis de ler.',
    'D2': 'O "O" deixa de parecer letra.',
    'D4': 'Vão entre O e D quebra a palavra.',
    'K5': 'O "O" aberto e a perna do R solta.',
}


def nota(cod):
    return sum(NOTAS[cod][0])


def base(cod, nome, pasta, stem, porques, claro='claro', escuro='escuro'):
    item = dict(cod=cod, nome=nome, porques=porques, base=True)
    for chave, tema in (('claro', claro), ('escuro', escuro)):
        if pasta == 'rodada-03':
            item[chave] = f'../../rodada-03/{stem}-{tema}-grande.png'
            item[chave + '40'] = f'../../rodada-03/{stem}-{tema}-40px.png'
        else:
            item[chave] = f'../../rodada-11/{stem}-{tema}.png'
            item[chave + '40'] = f'../../rodada-11/{stem}-40px-{tema}.png'
    return item


def link(texto, url):
    return f'[{texto}]({url})'


KOHAKU = link('carpa kohaku', 'https://en.wikipedia.org/wiki/Kohaku_(fish)')
BASES = [
    base('V4', 'Terminal', 'rodada-11', '04-terminal', {
        'Forma': 'G de koi e ODRI montado com caracteres miúdos, como texto caindo na tela.',
        'Fonte': 'Letras formadas por katakana em grade.',
        'Cor': 'Koi vermelho e caracteres neutros.',
        'Referência': link('chuva de código', 'https://en.wikipedia.org/wiki/Matrix_digital_rain'),
        'Ponto fraco': 'A 40 px o ODRI vira pontilhado.'}),
    base('V6', 'Escamas', 'rodada-11', '06-escamas', {
        'Forma': 'ODRI cheio, com arcos vazados repetidos.',
        'Fonte': 'Letra redonda pesada.',
        'Cor': 'Koi vermelho e letras neutras.',
        'Referência': link('padrão seigaiha', 'https://commons.wikimedia.org/wiki/Category:Seigaiha'),
        'Ponto fraco': 'Os arcos viram granulado no tamanho pequeno.'}),
    base('V7', 'Abas', 'rodada-11', '07-abas', {
        'Forma': 'Cada letra de koi vazada numa aba vermelha, todas sobre uma régua.',
        'Fonte': 'Letras feitas de peixes.',
        'Cor': 'Só vermelho; o peixe é o fundo do tema.',
        'Referência': link('interface em abas', 'https://en.wikipedia.org/wiki/Tab_(interface)'),
        'Ponto fraco': 'É a mais larga e o D fica difícil.'}),
    base('V9', 'Gravura', 'rodada-11', '09-gravura', {
        'Forma': 'O nome em koi desenhado só pelo contorno.',
        'Fonte': 'Letras feitas de peixes.',
        'Cor': 'Uma tinta vermelha.',
        'Referência': link('técnica da linogravura', 'https://en.wikipedia.org/wiki/Linocut'),
        'Ponto fraco': 'Quase invisível a 40 px no tema claro.'}),
    base('4D', 'G de koi + ODRI', 'rodada-03', '04-vermelho', {
        'Forma': 'O G são dois koi; ODRI é uma letra redonda e cheia.',
        'Fonte': 'Redonda própria em pixel.',
        'Cor': 'G vermelho, ODRI neutro que troca com o tema.',
        'Referência': KOHAKU,
        'Ponto fraco': 'O G fino pesa menos que o resto.'}, 'washi', 'sumi'),
    base('5E', 'GODRI de koi', 'rodada-03', '05-vermelho', {
        'Forma': 'Todas as letras feitas de peixes.',
        'Fonte': 'Os próprios koi.',
        'Cor': 'Uma cor, vermelho.',
        'Referência': KOHAKU,
        'Ponto fraco': 'D e R menos claros; detalhe fino a 40 px.'}, 'washi', 'sumi'),
]
TEMAS = [('terminal', 'Terminal', 'V4'), ('escamas', 'Escamas', 'V6'), ('abas', 'Abas', 'V7'),
         ('gravura', 'Gravura', 'V9'), ('linha-4d', 'Linha 4D', '4D'), ('linha-5e', 'Linha 5E', '5E')]


def novas(pasta):
    texto = open(os.path.join(V12, pasta, 'porques.md'), encoding='utf-8').read()
    stems = {f[:2].upper(): f[:-4] for f in os.listdir(os.path.join(V12, pasta)) if f.endswith('.svg')}
    itens = []
    for bloco in re.split(r'^## ', texto, flags=re.M)[1:]:
        titulo, *linhas = bloco.strip().splitlines()
        cod, nome = titulo.split(' ', 1)
        cod = cod.rstrip('.')
        campos = {}
        for linha in linhas:
            chave, sep, valor = linha.lstrip('- ').partition(': ')
            if sep:
                valor = valor.strip()
                campos[chave] = valor if valor.startswith(('http', '[')) else valor[:1].upper() + valor[1:]
        item = dict(cod=cod, nome=nome, porques=campos, base=False)
        for tema in ('claro', 'escuro'):
            item[tema] = f'../{pasta}/{stems[cod]}-{tema}.png'
            item[tema + '40'] = f'../{pasta}/{stems[cod]}-40px-{tema}.png'
        itens.append(item)
    assert len(itens) == 5, (pasta, len(itens))
    return itens


def html_de(markdown):
    """Converte links markdown e URLs soltas em <a>."""
    s = markdown.replace('&', '&amp;').replace('<', '&lt;').replace('"', '&quot;')
    padrao = r'\[([^\]]+)\]\((https://(?:[^()\s]|\([^()\s]*\))+)\)|(https://[^\s,]+(?:\([a-z]+\))?)'

    def troca(m):
        url = m.group(2) or m.group(3).rstrip('.')
        rotulo = m.group(1) or url.split('/')[2]
        return f'<a href="{url}" target="_blank" rel="noopener noreferrer">{rotulo}</a>'

    return re.sub(padrao, troca, s)


PAGINA = r'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Godri: comparação das logos</title>
<link rel="icon" href="../../rodada-03/04-vermelho-washi-40px.png">
<style>
:root{--bg:#F2EFE3;--card:#F2EFE3;--fg:#1F2328;--sub:#5b5a55;--linha:#cfc9b6;--ac:#D8452B}
:root[data-tema=escuro]{--bg:#0F1117;--card:#0F1117;--fg:#E8E3D8;--sub:#a29e95;--linha:#30333d}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.5 "Yu Gothic UI","Hiragino Sans",system-ui,sans-serif}
header,main,footer{max-width:1500px;margin:0 auto;padding:16px}
h1{font-size:24px;margin:0 0 4px}h2{font-size:20px;margin:36px 0 12px;border-bottom:2px solid var(--ac);padding-bottom:4px}
h3{font-size:16px;margin:0}
p{margin:4px 0}
nav{position:sticky;top:0;background:var(--bg);border-bottom:1px solid var(--linha);z-index:1}
nav div{max-width:1500px;margin:0 auto;padding:8px 16px;display:flex;flex-wrap:wrap;gap:6px}
button{font:inherit;background:transparent;color:var(--fg);border:1px solid var(--linha);border-radius:2px;padding:5px 11px;cursor:pointer}
button[aria-pressed=true]{background:var(--ac);border-color:var(--ac);color:#fff}
button:focus-visible,a:focus-visible{outline:2px solid var(--ac);outline-offset:2px}
.grade{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,400px),1fr));gap:14px}
article{border:1px solid var(--linha);padding:12px;background:var(--card);min-width:0}
article.base{border:2px solid var(--ac)}
.topo{display:flex;justify-content:space-between;gap:8px;align-items:flex-start}
.selo{color:var(--ac);font-size:12px}
.grande{display:flex;align-items:center;justify-content:center;height:150px;margin:8px 0}
.grande img{max-width:100%;max-height:150px;image-rendering:pixelated}
.mini{display:flex;align-items:center;gap:10px;color:var(--sub);font-size:12px;overflow-x:auto}
.mini img{height:40px;flex:none;image-rendering:pixelated}
dl{margin:10px 0 0;font-size:13px}dt{color:var(--sub);margin-top:6px}dd{margin:0;overflow-wrap:anywhere}
a{color:inherit;text-decoration-color:var(--ac)}
.notas{display:flex;flex-wrap:wrap;gap:4px 12px;font-size:12px;border-top:1px solid var(--linha);padding-top:8px;margin-top:10px}
.notas b{color:var(--ac)}
.def{border-left:3px solid var(--ac);padding-left:8px;font-size:13px;margin-top:8px}
#temas{scroll-margin-top:100px}
#final{display:grid;grid-auto-flow:column;grid-auto-columns:min(100%,320px);gap:12px;overflow-x:auto}
#final figure{margin:0;border:1px solid var(--linha);padding:10px}
#final .mini{margin-top:6px}
footer{color:var(--sub);font-size:13px;border-top:1px solid var(--linha);margin-top:32px}
</style>
</head>
<body>
<header>
<h1>Godri: comparação das logos</h1>
<p>Seis bases e trinta variações. Em cada tema a base vem primeiro, com borda vermelha.</p>
<p>Nota de 1 a 5 em cinco critérios, total até 25. A fidelidade mede a proximidade com a base; por isso toda base recebe 5.</p>
</header>
<nav aria-label="Controles"><div id="controles">
<button id="tema" aria-pressed="false">Tema escuro</button>
</div></nav>
<main>
<section><h2>Suas favoritas</h2><p id="vazio">Toque em "Favoritar" para montar a comparação lado a lado.</p><div id="final"></div></section>
<div id="temas"></div>
</main>
<footer>Imagens lidas das pastas vizinhas. Os favoritos ficam salvos neste navegador.</footer>
<script>
const D = __DADOS__;
const $ = (s, r = document) => r.querySelector(s);
const el = (tag, attrs = {}, html) => {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  if (html !== undefined) e.innerHTML = html;
  return e;
};
const ler = (k, padrao) => { try { return JSON.parse(localStorage.getItem(k)) ?? padrao; } catch { return padrao; } };
const gravar = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch {} };
let tema = ler('godri-tema', matchMedia('(prefers-color-scheme: dark)').matches ? 'escuro' : 'claro');
let favs = ler('godri-favs', []).filter(c => D.itens[c]);
let filtro = 'todos';

const img = (it, pequeno) => el('img', {
  'data-claro': it['claro' + (pequeno ? '40' : '')], 'data-escuro': it['escuro' + (pequeno ? '40' : '')],
  src: it[tema + (pequeno ? '40' : '')], alt: it.cod + ' ' + it.nome + (pequeno ? ' a 40 px' : ''),
});
const figura = it => {
  const g = el('div', { class: 'grande' }); g.append(img(it, false));
  const m = el('div', { class: 'mini' }, '<span>40 px</span>'); m.append(img(it, true));
  return [g, m];
};
function cartao(it) {
  const a = el('article', { class: it.base ? 'base' : '', 'data-cod': it.cod });
  const topo = el('div', { class: 'topo' });
  topo.append(el('div', {}, (it.base ? '<span class="selo">Base do tema</span>' : '') + `<h3>${it.cod} · ${it.nome}</h3>`));
  const b = el('button', { 'data-fav': it.cod }, 'Favoritar');
  b.onclick = () => favoritar(it.cod);
  topo.append(b);
  const dl = el('dl', {}, Object.entries(it.porques).map(([k, v]) => `<dt>${k}</dt><dd>${v}</dd>`).join(''));
  const notas = el('div', { class: 'notas' },
    D.criterios.map((c, i) => `<span>${c} <b>${it.notas[i]}</b></span>`).join('') + `<span>Total <b>${it.total}/25</b></span>`);
  a.append(topo, ...figura(it), dl, notas, el('p', {}, it.comentario));
  if (it.defeito) a.append(el('div', { class: 'def' }, 'Defeito: ' + it.defeito));
  return a;
}
function favoritar(cod) {
  favs = favs.includes(cod) ? favs.filter(c => c !== cod) : [...favs, cod];
  gravar('godri-favs', favs);
  desenharFinal();
}
function desenharFinal() {
  const f = $('#final');
  f.replaceChildren(...favs.map(cod => {
    const it = D.itens[cod];
    const fig = el('figure', { 'data-cod': cod }, `<h3>${cod} · ${it.nome} (${it.total})</h3>`);
    const b = el('button', {}, 'Remover'); b.onclick = () => favoritar(cod);
    fig.append(...figura(it), b);
    return fig;
  }));
  $('#vazio').hidden = favs.length > 0;
  for (const b of document.querySelectorAll('[data-fav]')) {
    const on = favs.includes(b.dataset.fav);
    b.setAttribute('aria-pressed', on); b.textContent = on ? 'Favorita' : 'Favoritar';
  }
}
function aplicarTema() {
  document.documentElement.dataset.tema = tema;
  $('#tema').setAttribute('aria-pressed', tema === 'escuro');
  for (const i of document.querySelectorAll('img[data-claro]')) i.src = i.dataset[tema];
}
$('#tema').onclick = () => { tema = tema === 'claro' ? 'escuro' : 'claro'; gravar('godri-tema', tema); aplicarTema(); };
for (const [id, nome] of [['todos', 'Todos'], ...D.temas.map(t => [t.id, t.nome])]) {
  const b = el('button', { 'data-filtro': id, 'aria-pressed': id === filtro }, nome);
  b.onclick = () => {
    filtro = id;
    for (const x of document.querySelectorAll('[data-filtro]')) x.setAttribute('aria-pressed', x.dataset.filtro === id);
    for (const s of document.querySelectorAll('#temas section')) s.hidden = id !== 'todos' && s.dataset.tema !== id;
    $('#temas').scrollIntoView();
  };
  $('#controles').append(b);
}
for (const t of D.temas) {
  const s = el('section', { 'data-tema': t.id }, `<h2>${t.nome}</h2>`);
  const g = el('div', { class: 'grade' });
  g.append(...t.cods.map(c => cartao(D.itens[c])));
  s.append(g);
  $('#temas').append(s);
}
desenharFinal();
aplicarTema();
</script>
</body>
</html>
'''


def fonte(tam, negrito=False):
    nome = 'YuGothB.ttc' if negrito else 'YuGothM.ttc'
    return ImageFont.truetype(nome, tam)


def abrir(rel, caixa=None):
    im = Image.open(os.path.normpath(os.path.join(HERE, rel))).convert('RGBA')
    if caixa:
        k = min(caixa[0] / im.width, caixa[1] / im.height, 1)
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    return im


def colar(folha, im, x, y):
    folha.paste(im, (x, y), im)


def folha_geral(temas, itens):
    largura, meia, alt, cab = 1080, 540, 250, 66
    folha = Image.new('RGB', (largura, 90 + len(temas) * (cab + 3 * alt)), CLARO)
    d = ImageDraw.Draw(folha)
    d.text((20, 20), 'Godri: as 36 logos por tema', font=fonte(34, True), fill=TINTA)
    y = 90
    for t in temas:
        d.rectangle((0, y, largura, y + cab - 8), fill=VERM)
        d.text((20, y + 8), t['nome'], font=fonte(30, True), fill=CLARO)
        y += cab
        for i, cod in enumerate(t['cods']):
            it = itens[cod]
            x, yy = (i % 2) * meia, y + (i // 2) * alt
            if it['base']:
                d.rectangle((x + 4, yy, x + meia - 5, yy + alt - 8), outline=VERM, width=4)
            d.text((x + 16, yy + 6), f"{cod}  {it['nome']}", font=fonte(24, True), fill=TINTA)
            d.text((x + meia - 16, yy + 6), f"{it['total']}", font=fonte(24, True), fill=VERM, anchor='ra')
            im = abrir(it['claro'], (meia - 24, 150))
            colar(folha, im, x + (meia - im.width) // 2, yy + 42 + (150 - im.height) // 2)
            mini = abrir(it['claro40'])
            colar(folha, mini, x + (meia - mini.width) // 2, yy + 196)
        y += 3 * alt
    folha.save(os.path.join(HERE, 'comparacao.png'), optimize=True)


def folha_final(itens):
    colunas = (600, 600, 440)
    largura, alt = sum(colunas), 290
    folha = Image.new('RGB', (largura, 70 + len(FINALISTAS) * alt), CLARO)
    d = ImageDraw.Draw(folha)
    for x, rotulo in ((0, 'Claro'), (600, 'Escuro'), (1200, '40 px')):
        d.text((x + 20, 18), rotulo, font=fonte(30, True), fill=TINTA)
    for j, (cod, motivo) in enumerate(FINALISTAS.items()):
        it = itens[cod]
        y = 70 + j * alt
        d.rectangle((600, y, 1200, y + alt), fill=ESCURO)
        d.rectangle((1420, y, largura, y + alt), fill=ESCURO)
        d.line((0, y, largura, y), fill=VERM, width=2)
        d.text((20, y + 10), f"{cod}  {it['nome']}  ({it['total']}/25)", font=fonte(24, True), fill=TINTA)
        d.text((620, y + 14), motivo, font=fonte(19), fill=PAPEL)
        for x, tema in ((0, 'claro'), (600, 'escuro')):
            im = abrir(it[tema], (560, 220))
            colar(folha, im, x + (600 - im.width) // 2, y + 52 + (220 - im.height) // 2)
        for x, tema in ((1200, 'claro'), (1420, 'escuro')):
            im = abrir(it[tema + '40'], (210, 40))
            colar(folha, im, x + (220 - im.width) // 2, y + 125)
    folha.save(os.path.join(HERE, 'finalistas.png'), optimize=True)


TEXTO = '''# Decisão das logos

## Recomendação

- **Candidata principal: A4, aba única (22/25).** Diz o nome de primeira, diz "navegador" sem legenda e aguenta 40 px. Usa o G de koi da 4D sem mudança, então nada do que já funciona se perde.
- **Ícone: o G de dois koi em vermelho, sozinho** (o mesmo da 4D). É a única parte que identifica o Godri sem o nome.
- **Se a moldura incomodar:** usar a 4D como principal. É o mesmo nome sem a aba, e a aba fica para capa e material de divulgação.
- **Falta antes de publicar o ícone:** um desenho próprio para 16 e 32 px. Nenhum dos 36 foi desenhado nesses tamanhos, e o G reduzido perde os peixes.
- **Ressalva sobre a A4:** o contorno da aba tem traço fino. Abaixo de 40 px, usar só o G.

## Finalistas

__FINAL__

Ver `finalistas.png`. A 5E entra com 19 pontos, abaixo de outras de 20, porque é a única forma de manter o nome inteiro em koi.

## Por que as outras ficaram atrás

- **Terminal.** T1 é finalista. T4 (20) faz trabalho parecido com a A4, com moldura mais pesada. T2, T3 e T5 perdem o japonês ou o peso das letras a 40 px. A base V4 não se lê no ícone.
- **Escamas.** A E2 (19) é a melhor, mas o efeito some justamente no tamanho pequeno e sobra quase a 4D. E1, E3 e E4 leem como entalhe, estêncil ou listra. E5 e V6 viram ruído.
- **Abas.** A2 (20) é muito boa, porém o G perde a peça no ícone; a A1 resolve a cortina com mais identidade. A3 tem degraus sutis, A5 não lembra navegador, V7 é larga.
- **Gravura.** O tema inteiro depende de traço fino ou textura. Serve para ilustração e capa, não para logo.
- **Linha 4D.** Só a D3 melhora a 4D. D1, D2 e D4 mexem na forma das letras e perdem a leitura; D5 é correta e sem relação com koi.
- **Linha 5E.** A K4 lê melhor que a 5E, mas troca o koi por geometria. K1, K2, K3 e K5 somam detalhe e não resolvem o D, o O e o R.

## Defeitos encontrados

__DEFEITOS__

Não encontrei peixe cortado nas imagens revisadas.

## Ranking

| # | Código | Nome | Lê | 40 px | Orig. | Naveg./koi | Fidel. | Total |
|---|---|---|---|---|---|---|---|---|
__RANKING__

A fidelidade das seis bases vale 5 por definição. Sem esse critério, V4 e V9 ficam no fim da lista.
'''


def main():
    bases = {b['cod']: b for b in BASES}
    itens, temas = {}, []
    for pasta, nome, cod_base in TEMAS:
        lista = [bases[cod_base]] + novas(pasta)
        temas.append(dict(id=pasta, nome=nome, cods=[i['cod'] for i in lista]))
        for i in lista:
            itens[i['cod']] = i
    assert set(itens) == set(NOTAS), set(itens) ^ set(NOTAS)
    for cod, i in itens.items():
        i['notas'], i['comentario'] = NOTAS[cod]
        i['total'] = nota(cod)
        i['defeito'] = DEFEITOS.get(cod, '')
        for chave in ('claro', 'escuro', 'claro40', 'escuro40'):
            assert os.path.isfile(os.path.join(HERE, i[chave])), i[chave]

    web = {c: {**i, 'porques': {k: html_de(v) for k, v in i['porques'].items()}} for c, i in itens.items()}
    dados = json.dumps(dict(criterios=CRITERIOS, temas=temas, itens=web), ensure_ascii=False).replace('</', '<\\/')
    with open(os.path.join(HERE, 'comparacao.html'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(PAGINA.replace('__DADOS__', dados))

    folha_geral(temas, itens)
    folha_final(itens)

    ordem = sorted(itens, key=lambda c: -nota(c))
    ranking = '\n'.join(
        f"| {n} | {c} | {itens[c]['nome']} | " + ' | '.join(map(str, NOTAS[c][0])) + f' | {nota(c)} |'
        for n, c in enumerate(ordem, 1))
    final = '\n'.join(f"- **{c}, {itens[c]['nome']} ({nota(c)}):** {m}" for c, m in FINALISTAS.items())
    defeitos = '\n'.join(f'- **{c}:** {t}' for c, t in DEFEITOS.items())
    with open(os.path.join(HERE, 'decisao.md'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(TEXTO.replace('__FINAL__', final).replace('__DEFEITOS__', defeitos).replace('__RANKING__', ranking))


if __name__ == '__main__':
    main()
