# Anatomia do G original (medida)

Fonte: `godri/assets/icons/koi-g/v2/{engine.py, scenes.py, directions.py}`, ícone de 64 px de grade
(`A_best_512.png`); escuro: `v5_dark/make.py`. Medidas em pixels da grade de 64.

## Koi grande (kohaku)

- Comprimento do corpo: 83,1 px no eixo (arco de raio 19,2 px, 248 graus). Cauda: mais 10,9 px.
- Largura máxima: 12,5 px (W = 0,098). Proporção comprimento/largura do corpo: cerca de 6,6.
- Perfil (posição ao longo do corpo : meia-largura relativa):
  0:0 · 0,012:0,52 · 0,05:0,80 · 0,14:0,95 · 0,27:1,00 · 0,44:0,86 · 0,64:0,58 · 0,84:0,38 · 1:0,32.
  Mais largo a 27%; afina de forma contínua até um pedúnculo de um terço da largura.
- Cabeça: redonda e cheia (52% da largura já a 1% do comprimento), sem focinho nem boca desenhada.
- Olhos: dois pontos escuros pequenos, um de cada lado, a cerca de 12% do comprimento.
- Barbilhões: não aparecem. Narinas: desligadas abaixo de 96 px.
- Peitorais: 7,7 px, a 20% do comprimento, abertas 55 graus, pontudas. Pélvicas perto de 56%, menores.
- Dorsal: só uma linha de crista clara sobre o dorso (cerca de 17% a 82%), interrompida 1 em cada 4 px.
- Cauda: bifurcada, dois lóbulos pontudos, abertura 1,25, com 3 raios. Acompanha a curva do corpo.
- Manchas: poucas e grandes, vermelhas, de borda orgânica, atravessando o corpo; a crista aparece mais
  clara sobre elas.
- Sombreado: 1 px de luz em cima e à esquerda, 2 px de sombra embaixo e à direita, 3 tons chapados.
- Contorno: 1 px, verde-azulado escuro `#12302F`, em volta do peixe inteiro.
- Curvatura: arco quase circular, contínuo, sem trecho reto.

## Koi pequeno (dourado)

- Corpo 17,8 px, cauda 7 px, largura 6 px (W = 0,047). Peitorais 0,10.
- Reto, horizontal, dentro da boca do G, fazendo a barra da letra.
- Em relação ao grande: cerca de 1/5 do comprimento e 1/2 da largura.

## Paleta

| Parte | Luz | Base | Sombra |
|---|---|---|---|
| Branco (kohaku) | `#FBF6EA` | `#E9E1CF` | `#A9B2B0` |
| Vermelho | `#EE6A45` | `#D8452B` | `#A52E22` |
| Dourado | `#F7D26B` | `#E6B547` | `#B8842F` |
| Contorno | `#12302F` | | |

Escuro: a mesma forma, em cores chapadas próximas às do claro (branco e dourado claros, sem dithering);
só o contorno escurece.

## Espaço entre os dois peixes

No original eles se tocam: os preenchimentos ficam encostados e os contornos se sobrepõem em 6 px
(folga de -1 px), na cauda do dourado com a cabeça do grande. Na v9 só o dourado sobe 4 px (translação
inteira, sem redesenhar), e a folga passa a 2 px. O kohaku não mudou.

## v3, versão 2 (referência de composição)

- Mesmo desenhista, corpo mais fino no O, D, R, I (W = 0,078) e pedúnculo mais grosso (0,46 contra 0,32).
- Cauda um pouco mais fechada (1,1).
- Manchas menores e mais numerosas que no G.
- O G é o do original. No O, D e R há cabeça sobre cauda e peixe coberto por outro; é o que a v9 tira.

## O que a v8 mudou (e voltou na v9)

- Outro desenhista de peixe: corpo em tubo de largura quase uniforme, sem o afinamento do perfil.
- Textura granulada no corpo todo, no lugar de 3 tons chapados.
- Caudas quadradas e retas, no lugar de dois lóbulos pontudos.
- Cabeças com focinho marrom e olhos grandes; o original tem cabeça lisa e olhos pequenos.
- Manchas em quase todos os peixes, inclusive nos dourados, e uma na testa de cada um.
- Hastes rígidas e G refeito, diferente do ícone.

## Composição da v9

- G: o do original (dourado 4 px acima).
- O: dois kohaku em roda.
- D: kohaku na haste e kohaku na barriga, com cores próximas para ler como uma letra só.
- R: kohaku na haste, kohaku no bojo, dourado manchado na perna, saindo da cintura.
- I: um dourado manchado.
- Todos os peixes de O, D, R, I derivam do G: perfil do corpo, cabeça, barbatanas, cauda em forquilha,
  sombreado e contorno. Os dourados usam as mesmas manchas vermelhas do kohaku.
