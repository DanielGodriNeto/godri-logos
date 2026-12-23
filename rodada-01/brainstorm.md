# Godri: brainstorm do logo

Base: o ícone novo (`originais/`): kohaku em C com a cauda no alto, koi dourada como barra do G. O desenho não muda. Muda o acabamento.

## Perguntas
- Onde o logo vive: barra de abas (16 px), atalho (32/48), README e site (256+, logotipo).
- Liso ou pixel: nunca meio-termo.
- Cores: vermelho da koi `#d8452b`, dourado, Sumi `#0e1116`, Washi `#f4efe3`.

## Ideias
| Ideia | Situação |
|---|---|
| Os pixels originais, soltos do lago | p1 |
| Selo hanko vermelho, koi vazada | p2 |
| Vetor liso com contorno de tinta e letras finas espaçadas | p3 |
| O próprio peixe é o "G" da palavra; disco como ícone | p4 |
| 1 bit vermelho, estilo terminal, letras condensadas | p5 |
| Nome em kanji ou katakana ao lado | descartada: ilegível para o público e não é o nome |
| Letras feitas de escamas | descartada: some abaixo de 48 px |
| Palavra dentro do lago | descartada: vira ilustração, não logo |
| Terceira koi como pingo do I | descartada: GODRI é maiúsculo e a terceira koi já foi removida do ícone |

## Letras e licença
Todas as letras de GODRI foram desenhadas em `build.py` e saem como paths ou pixels. Nenhuma fonte entra no logo. Bahnschrift aparece só nos rótulos das pranchas.

## Regerar
`python -B build.py` (Pillow, numpy, OpenCV, CairoSVG). Lê a geometria de `godri/assets/icons/koi-g/v2`, sem alterar o repo.
