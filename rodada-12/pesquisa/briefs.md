# Briefs da v12: 30 conceitos

As razões de cada escolha estão em `brainstorm.md` e as referências, com link, em `inspiracoes.md`.

## Regras que valem para todos

- **Tinta:** vermelho `#d8452b` mais o neutro do tema (claro `#e8e3d8` no escuro, `#1f2328` no claro). Nada de terceira cor.
- **Pixel:** grade inteira, borda dura. Sem suavização, sem degradê, sem blur, sem rotação de imagem pronta.
- **Koi:** é o peixe das bases. Sempre inteiro, nunca cortado nem sobreposto. Onde dois se encontram, 2 px vazios (1 px na versão de 40 px).
- **Leitura:** GODRI na primeira olhada. Se a ideia brigar com a leitura, a leitura ganha.
- **Medidas atuais:** G de 46 × 56 px; ODRI neutro de 41 px de altura e traço de 9. A 40 px: G de 28 × 36, ODRI de 27 e traço de 5. O motor da rodada 11 aceita até 320 × 70 px na prancha.
- **Peças prontas:** `gmark`, `koiletter`, `fish` e `letter` em `rodada-11/motor.py`.
- **40 px é outro desenho**, não a versão grande reduzida.
- **Proibido:** sol com raios, marca de terceiros, glifos ou verde do Matrix, japonês sem sentido.
- **Fora desta rodada:** gota, cursor, sol, reflexo, um peixe por letra, linha d'água.

### Japonês permitido

- **ゴドリ**: "Godri" em katakana, lido go-do-ri. É transcrição do nome, não palavra. Ordem fixa: ゴ, ド, リ.
- **鯉**: koi, carpa. 18 traços. Só usar com 16 px ou mais; abaixo disso vira borrão.
- O sinal ゛ faz parte da letra. Sem ele, ゴ vira コ (ko) e ド vira ト (to).
- リ (ri) tem dois traços verticais separados, e o da direita desce e curva. Não aproximar de ソ nem de ン.

Glifos de 7 linhas, conferidos contra uma fonte japonesa do sistema:

```
ゴ          ド          リ
#####.#.#   .#...#.#   #...#
....#....   .#......   #...#
....#....   .#......   #...#
....#....   .###....   #...#
....#....   .#..#...   ....#
....#....   .#......   ...#.
#####....   .#......   .##..
```

## 1. Terminal japonês

A rodada 11 nº 4 usa kana sorteado em matriz fina. Aqui o texto tem sentido e a letra tem peso.

### T1. Painel de estação
- **Ideia:** o nome acabou de virar no painel de lâminas.
- **Construção:** cinco placas neutras de cantos retos, 2 px entre elas. **G**: koi vermelho inteiro sobre a placa. **O, D, R, I**: vazados na placa, traço de 9 px. Um fio de 1 px corta cada placa no meio e para 2 px antes do koi. Abaixo, à direita, ゴドリ pequeno em neutro.
- **Referência:** painel da estação Sakai; painel da Keikyu.
- **Risco:** parecer as abas da rodada 11 nº 7. Evitar com placa neutra, separada, sem base comum e com o fio no meio.
- **40 px:** placas de 38 px, fio de 1 px, sem ゴドリ.

### T2. Chuva de ゴドリ
- **Ideia:** a chuva de código que só sabe escrever o nome.
- **Construção:** **G** koi vermelho. **O, D, R, I** cheios em neutro, traço de 9 px. De cada haste vertical sai uma coluna de kana de 7 px, na ordem ゴ, ド, リ de cima para baixo: duas ou três para cima, uma para baixo. O último kana de cada coluna é vermelho. As colunas têm comprimentos diferentes.
- **Referência:** origem do código do Matrix em katakana; ROM de kana do JIS X 0201.
- **Risco:** copiar o filme. Evitar com letras cheias, kana sem espelhar, vermelho e neutro, só três glifos.
- **40 px:** só as letras cheias e um risco de 1 px por haste.

### T3. Letreiro de LED
- **Ideia:** o nome aceso num letreiro de estação.
- **Construção:** **O, D, R, I** em matriz de 5 × 7 pontos, o I com 3 colunas. Ponto de 5 × 5 px com 1 px de vão. **G** koi vermelho sólido, na altura da matriz mais a cauda. Pontos apagados: 1 px neutro no centro da célula, só dentro da caixa das letras.
- **Referência:** letreiro de LED no aeroporto.
- **Risco:** pontos apagados sujarem o vazio de O, D e R. Se sujarem, tirar.
- **40 px:** ponto de 3 px com vão de 1, sem pontos apagados.

### T4. Janela PC-98
- **Ideia:** o Godri como programa num computador japonês de 1982.
- **Construção:** moldura neutra dupla, de dois fios de 1 px com 1 px entre eles. O fio de cima abre para o título ゴドリ. Dentro, **G** koi vermelho e **O, D, R, I** em letra gótica de 16 pontos ampliada 2 vezes, traço de 6 px. Embaixo, uma linha de cinco blocos vazios, como o menu de funções do MSX.
- **Referência:** PC-9800; foto do MSX BASIC; DotGothic16 como guia.
- **Risco:** a moldura encolher o nome. O nome ocupa pelo menos 60% da altura. Não usar cursor.
- **40 px:** só a moldura simples de 1 px e o nome, sem título nem menu.

### T5. Placa e neon
- **Ideia:** uma rua de placas à noite.
- **Construção:** à esquerda, placa vertical vermelha com ゴ, ド, リ empilhados e vazados. Ao lado, **G** koi vermelho e **O, D, R, I** como tubo: duas linhas neutras de 2 px com 3 px entre elas, cada letra com uma emenda de 3 px. Emendas: O embaixo, D no canto alto da haste, R na junção da perna, I no meio.
- **Referência:** neon de Kabukicho; cortina com katakana.
- **Risco:** pedir brilho. Não pode: o tubo se explica pela linha dupla e pela emenda.
- **40 px:** sem placa. Tubo vira traço cheio de 5 px com a emenda de 1 px.

## 2. Escamas

A rodada 11 nº 6 cobre ODRI com seigaiha. Aqui nenhuma usa arcos concêntricos.

### E1. Uroko
- **Ideia:** a letra e o fundo são escamas que trocam de lugar.
- **Construção:** **O, D, R, I** em blocos de 8 × 8 px. Cada bloco da borda é cortado na diagonal em degraus de 1 px. Por dentro, triângulos cheios e vazios alternados, com o cheio sempre maior, para a massa passar de 65%. **O** com quatro cantos cortados, **D** com os dois da direita, **R** com perna em diagonal de triângulos, **I** com três triângulos vazados na vertical. **G** koi liso.
- **Referência:** uroko, com figura e fundo em troca.
- **Risco:** três triângulos empilhados em pirâmide lembram o brasão Hojo e uma marca de jogo. Usar sempre em fila, nunca em pirâmide.
- **40 px:** letra cheia; triângulos só na borda.

### E2. Ginrin
- **Ideia:** só algumas escamas brilham.
- **Construção:** **O, D, R, I** cheios, traço de 11 px. Uma faixa de duas fileiras de escamas em U, 5 × 4 px, vazadas, atravessa as quatro letras na mesma altura, no terço de cima. No **R** ela passa pela barriga; no **I**, cabem duas escamas. **G** com a mesma faixa na parte cheia do koi, se couber sem tocar nas manchas.
- **Referência:** kin-gin-rin, tipo kado, em que só a borda brilha.
- **Risco:** a faixa parecer um corte. As escamas não encostam na borda da letra: 2 px cheios em volta.
- **40 px:** uma fileira com escamas de 3 px.

### E3. Sashiko
- **Ideia:** o nome costurado.
- **Construção:** **O, D, R, I** com contorno em ponto corrido: 4 px de linha, 2 de vão, 2 px de espessura. Por dentro, escama em degraus: linhas de pontos em ângulo reto, deslocadas a cada fileira. Os cantos sempre têm ponto, nunca vão. **G** koi sólido, como remendo aplicado, com pontos neutros por fora, a 2 px do peixe.
- **Referência:** detalhe de sashiko do Met.
- **Risco:** letra fraca ao lado do G. Contorno de 3 px se 2 não segurar.
- **40 px:** letra cheia com uma linha de pontos vazados no eixo do traço.

### E4. Telhado
- **Ideia:** escama vira telha, e a letra ganha beiral.
- **Construção:** sem linha interna de desenho: a escama está na silhueta. Cada letra tem três ou quatro fileiras horizontais, e cada fileira termina embaixo em meias-luas de 8 px. Entre fileiras, vão de 1 px que segue as meias-luas. **O** e **D** com quatro fileiras e buraco reto; **R** com a perna descendo um degrau por fileira; **I** com uma meia-lua por fileira. **G** koi liso.
- **Referência:** telhado hongawarabuki; escama grande de Taito.
- **Risco:** o buraco de D e O fechar. Buraco mínimo de 9 px de largura.
- **40 px:** só a última fileira tem meias-luas; o resto é cheio.

### E5. Matsuba
- **Ideia:** o koi da 5E troca as manchas por escamas de pinha.
- **Construção:** partir das letras da 5E. Corpo cheio em vermelho. No lugar das manchas, um ponto vazado de 2 × 2 px por escama, em fileiras alternadas que seguem a curva do corpo. Cabeça e cauda lisas. **G, O, D, R** com pontos; **I** com duas fileiras.
- **Referência:** matsuba, com centro da escama em outro tom.
- **Risco:** pontos em grade reta parecerem peneira. Eles seguem o eixo do peixe e param 2 px antes da borda.
- **40 px:** uma fileira de pontos de 1 px no dorso.

## 3. Abas

A rodada 11 nº 7 usa cinco abas vermelhas iguais, com koi vazado e base comum.

### A1. Noren
- **Ideia:** a barra de abas é a cortina da loja, e a loja está aberta.
- **Construção:** uma vara neutra de 3 px atravessa tudo. Dela pendem cinco panos vermelhos por alças de 4 px. Fenda de 2 px entre panos, sem chegar à vara. A base de cada pano desce de 0 a 3 px a mais, em degraus. **G**, **O**, **D**, **R** e **I** são os koi da 5E vazados.
- **Referência:** noren do Brooklyn Museum; cortina de Morse; cortina com uma letra por pano.
- **Risco:** parecer a rodada 11 nº 7 virada. A vara neutra, as alças e a barra irregular precisam aparecer bem.
- **40 px:** vara de 2 px, panos retos, sem alças.

### A2. Shogi
- **Ideia:** cinco peças prontas para jogar, e uma já foi promovida.
- **Construção:** cinco peças de cinco lados: topo em ponta baixa e base mais larga, tudo em degraus. **G**: peça de contorno vermelho de 2 px com o koi vermelho dentro. **O, D, R, I**: peças cheias em neutro com a letra vazada, traço de 7 px. Todas do mesmo tamanho.
- **Referência:** peças de shogi; o verso promovido costuma ser vermelho.
- **Risco:** parecer casinha ou etiqueta. Ombros largos e ponta baixa, de 6 px.
- **40 px:** peças de 38 px; G sem contorno, só o koi no espaço da peça.

### A3. Fichário
- **Ideia:** uma aba ativa na frente, quatro esperando.
- **Construção:** cinco abas de papel em escada, cada uma 3 px mais baixa que a anterior e com 2 px de vão. **G**: aba da frente, cheia em vermelho, com o koi vazado e ligada à base, também vermelha. **O, D, R, I**: abas de contorno neutro de 2 px, com letra cheia neutra. Canto alto direito chanfrado em 4 px.
- **Referência:** pasta com aba; história das abas.
- **Risco:** a escada entortar a palavra. As letras ficam na mesma linha; só o topo das abas desce.
- **40 px:** sem escada; aba vermelha e quatro contornos de 1 px.

### A4. Aba única
- **Ideia:** o logo inteiro é uma aba aberta.
- **Construção:** uma aba larga em contorno neutro de 3 px, cantos de cima em degraus. A linha da base sai para os dois lados, e a aba fica aberta embaixo, como em navegador. Dentro, **G** koi vermelho no lugar do ícone da página e **O, D, R, I** cheios em neutro. Sem X e sem botão de mais.
- **Referência:** história das abas; pasta com aba.
- **Risco:** lembrar a interface de um navegador conhecido. Cantos em degrau de pixel, nunca curva lisa.
- **40 px:** contorno de 1 px e letras de 25 px. É a candidata mais segura para uso pequeno.

### A5. Hanafuda
- **Ideia:** cinco cartas na mesa, e juntas elas dizem o nome.
- **Construção:** cinco cartas verticais, moldura vermelha de 4 px, cantos com 1 px cortado, 3 px entre elas. Dentro, em positivo, os koi da 5E: **G, O, D, R, I**. O **I** ganha uma carta mais estreita. Folga de 3 px entre peixe e moldura. No **G**, a cauda não encosta na moldura.
- **Referência:** hanafuda de c. 1870.
- **Risco:** copiar figuras de baralho comercial. Só a moldura e a proporção vêm da carta.
- **40 px:** moldura de 2 px e letras da 5E na versão pequena.

## 4. Gravura

A rodada 11 nº 9 é um contorno fino e uniforme. Aqui há massa, peso e marca de ferramenta.

### G1. Linocut
- **Ideia:** o bloco de borracha, já entintado.
- **Construção:** um retângulo vermelho com borda irregular de 1 a 2 px. **G, O, D, R, I** da 5E vazados. Em volta das letras, sobras de goiva: riscos vazados de 1 × 4 a 1 × 7 px, que seguem o contorno do peixe a 3 px dele. O centro das áreas largas fica limpo.
- **Referência:** linocut de peixe.
- **Risco:** virar a rodada 11 nº 7 com ruído. É um bloco só, sem divisões, e os riscos têm direção.
- **40 px:** bloco e letras, com três ou quatro riscos.

### G2. Hachura
- **Ideia:** o koi aparece só pela sombra.
- **Construção:** koi da 5E sem contorno. Riscos vermelhos atravessam o corpo em três densidades: 3 px cheios e 1 vazio no dorso, 2 e 2 no meio, 1 e 2 na barriga. As manchas ficam vazias. **G, O, D, R**: os riscos giram com o corpo, em oito direções fixas. **I**: riscos horizontais. Cabeça e cauda cheias.
- **Referência:** hachura; água de Hiroshige em riscos.
- **Risco:** tremor visual na tela. Manter o dorso quase cheio, com pelo menos metade da área em tinta.
- **40 px:** duas densidades: cheio no dorso, riscos de 1 px na barriga.

### G3. Carpa de mestre
- **Ideia:** o koi das bases desenhado como em 1830.
- **Construção:** letras da 5E com contorno de 2 px. Escamas em losango curvo de 6 × 5 px: no dorso, cheias com borda vazada; na barriga, vazias com borda vermelha. Nadadeiras e cauda em raios de 1 px. Cabeça lisa, com olho e guelra. **G**: detalhe só no peixe grande; o pequeno fica cheio. **O, D, R, I**: mesma regra em todos os peixes.
- **Referência:** Hokusai 1831; Taito; Hiroshige 1852.
- **Risco:** detalhe demais. Só uma fileira de transição entre dorso e barriga.
- **40 px:** dorso cheio, barriga vazia, sem rede.

### G4. Selo
- **Ideia:** a assinatura do gravador, ao pé da obra.
- **Construção:** **G**: quadrado vermelho de 56 × 56 px, borda gasta em falhas de 1 a 2 px, koi inteiro vazado. **O, D, R, I**: neutros, cheios, traço de 9 px, alinhados à base do selo. Nada de texto japonês: selo com caractere errado é pior que selo sem caractere.
- **Referência:** selos de Takeuchi Seiho; selo em negativo (hakubun).
- **Risco:** o G sumir no quadrado e sobrar "ODRI". Folga de 5 px em volta do koi e contraste máximo.
- **40 px:** quadrado de 36 px. Serve sozinho como ícone do aplicativo.

### G5. Gyotaku
- **Ideia:** o peixe foi a própria matriz.
- **Construção:** letras da 5E quase cheias, sem manchas vazadas. A tinta falha em riscos de 1 px ao longo do corpo, mais juntos perto da cauda, e em pontos soltos na barriga. Cauda e nadadeiras em raios. **G, O, D, R, I**: falhas diferentes em cada peixe, até 20% da área. Borda do peixe sempre fechada.
- **Referência:** gyotaku.
- **Risco:** parecer arquivo corrompido. As falhas seguem o eixo do peixe, nunca ruído solto.
- **40 px:** duas falhas por letra.

## 5. A partir da 4D

O G vermelho continua igual ao da base. Muda o ODRI neutro.

### D1. Sandan
- **Ideia:** ODRI veste a mesma pele do G.
- **Construção:** **O, D, R, I** cheios em neutro, traço de 11 px, com manchas vazadas de borda nítida, como no G. **O** com três manchas, **D** com duas na barriga e haste lisa, **R** com uma na barriga e uma na perna, **I** com duas. Largura mínima de tinta em volta da mancha: 2 px.
- **Referência:** kohaku de cima; padrão sandan, de três manchas.
- **Risco:** lembrar vaca. Manchas largas, atravessadas no traço e poucas, nunca bolinhas.
- **40 px:** uma mancha por letra, duas no O.

### D2. Koi no vazio
- **Ideia:** o buraco do O é um koi.
- **Construção:** **O** neutro e pesado, 46 px de largura. O vazio central é a silhueta inteira de um koi, vertical, com cabeça para cima. **D, R, I** comuns, traço de 9 px, com buracos simples. **G** igual.
- **Referência:** animais em espaço negativo; uma letra só com o truque.
- **Risco:** o O parecer ficha ou moeda. O koi ocupa 70% da altura do O e tem as duas nadadeiras visíveis.
- **40 px:** koi de 5 × 17 px, sem nadadeiras, com cauda em V.

### D3. Edomoji
- **Ideia:** ODRI em letra de cartaz de teatro.
- **Construção:** letras largas, que enchem a caixa, com vazios estreitos de 5 px. Traço grosso de 13 px na horizontal e 11 na vertical, pontas arredondadas em degraus. **O** quase quadrado; **D** com barriga pesada embaixo; **R** com perna curva e gorda; **I** com leve cintura. **G** igual, 2 px de vão até o O.
- **Referência:** edomoji, família kanteiryu; Dela Gothic One para o peso.
- **Risco:** letra latina "fantasiada" de oriental. Nada de pinceladas em ponta nem traço de faca: só massa e vazio estreito.
- **40 px:** vazio de 3 px. Se D fechar, alargar.

### D4. Cauda na letra
- **Ideia:** as letras não são peixes, mas nadam junto.
- **Construção:** **O, D, R, I** em neutro, traço de 9 px, com uma terminação em forquilha igual à cauda do G, 7 px de abertura. **O**: abertura de 3 px no alto, com a ponta direita em cauda. **D**: cauda na ponta de baixo da haste, para a esquerda. **R**: cauda no fim da perna. **I**: cauda na base. Sem olho e sem nadadeira.
- **Referência:** cauda do G da 4D; carpa de Eisen.
- **Risco:** o O virar C ou Q. Abertura estreita e no alto. Se falhar, O fechado, sem cauda.
- **40 px:** cauda só no R e no I.

### D5. Katagami
- **Ideia:** molde de tingir quimono.
- **Construção:** **O, D, R, I** em neutro, cortados por pontes vazias de 2 px, da mesma largura da linha entre as manchas do G. **O**: duas pontes em diagonal oposta. **D**: uma em cima e uma embaixo, junto da haste. **R**: uma entre haste e barriga, uma na perna. **I**: uma ponte no terço de cima. **G** igual.
- **Referência:** katagami circular, com pontes de largura constante.
- **Risco:** parecer estêncil militar. Pontes inclinadas e finas, nunca verticais no centro.
- **40 px:** ponte de 1 px, uma por letra.

## 6. A partir da 5E

Todas as letras são koi das bases, inteiros.

### K1. Kohaku de verdade
- **Ideia:** a 5E ao contrário, como o peixe real.
- **Construção:** corpo vazio com contorno vermelho de 2 px e manchas vermelhas cheias. **G** com três manchas no peixe grande e o pequeno cheio. **O** com cinco no total, **D** com haste cheia e barriga manchada, **R** com haste e barriga manchadas e perna cheia, **I** com três. Manchas de borda reta, sem encostar no contorno do lado de dentro da curva.
- **Referência:** kohaku de cima.
- **Risco:** cair no contorno fino da rodada 11 nº 9. As manchas somam pelo menos 45% do corpo.
- **40 px:** contorno de 1 px e duas manchas por letra.

### K2. Duas tintas
- **Ideia:** dois koi por letra, um vermelho e um neutro.
- **Construção:** retoma o par branco e dourado da rodada 03 nº 2, agora com vermelho e neutro. **G**: grande vermelho com manchas, pequeno neutro. **O**: metade vermelha, metade neutra. **D**: haste neutra, barriga vermelha. **R**: haste e barriga vermelhas, perna neutra. **I**: neutro. Os neutros são cheios, sem manchas.
- **Referência:** 5E e rodada 03 nº 2; koi de uma cor no lago.
- **Risco:** o D ler como "I)" pela troca de cor. Vão de 2 px, não mais, e topo e base alinhados.
- **40 px:** igual, com vão de 1 px.

### K3. Cinco variedades
- **Ideia:** cada letra é um kohaku com nome próprio.
- **Construção:** uma tinta, corpo cheio e manchas vazadas; muda só o padrão. **G**: o da base. **O**: nidan, duas manchas grandes por peixe. **D**: inazuma, uma faixa em ziguezague na barriga; haste lisa. **R**: sandan, três manchas na haste, e barriga com uma. **I**: akamuji, todo cheio.
- **Referência:** padrões de kohaku.
- **Risco:** letras com pesos diferentes. Tinta entre 60% e 75% em todas, menos no I, que é fino e compensa.
- **40 px:** nidan e sandan viram uma e duas manchas; o ziguezague fica com um degrau.

### K4. Koi de 45 graus
- **Ideia:** o koi aprende a andar na grade.
- **Construção:** corpo de 11 px de largura constante, cabeça arredondada em dois degraus, cauda em V. O eixo só vira em 45 graus. **G** em oito lados, aberto à direita, com o pequeno reto no meio. **O**: dois koi em meio octógono. **D**: haste reta e barriga de três segmentos. **R**: haste, barriga de três segmentos e perna em diagonal. **I**: reto. Manchas em faixa, cortadas na perpendicular.
- **Referência:** fontes de pixel, em especial Press Start 2P; uroko em grade.
- **Risco:** peixe virar cano. Cabeça mais larga que a cauda e duas nadadeiras por peixe, sempre.
- **40 px:** corpo de 6 px, sem nadadeiras. Deve ser a 5E mais nítida em tamanho pequeno.

### K5. Grande e pequeno
- **Ideia:** a regra do G, um koi grande e um pequeno, vale para o nome todo.
- **Construção:** o grande tem manchas e o pequeno é cheio, em vermelho. **G** igual. **O**: grande em anel quase fechado, pequeno fecha os 25% que faltam. **D**: grande faz a barriga, com topo e base; pequeno em pé faz a haste, com 75% da altura ou mais. **R**: grande faz haste e barriga em um só corpo; pequeno faz a perna. **I**: um grande em pé, sozinho.
- **Referência:** o G das bases.
- **Risco:** o D ler como ")" se a haste encolher, e o R ler como P. Haste e perna têm largura mínima de 9 px.
- **40 px:** pequenos com 6 px de largura e vão de 1 px.

## Ordem sugerida

Começar por A4, G4, E2, D1 e K2: são as que mais prometem a 40 px. Maior risco de não funcionar pequeno: E3, G2 e G3.
