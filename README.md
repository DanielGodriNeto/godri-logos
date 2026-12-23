# godri-logos

Estudos de logo do navegador [Godri](https://github.com/DanielGodriNeto/godri).

**Estudos em andamento. Nenhuma é a logo final.**

*Logo studies for the [Godri](https://github.com/DanielGodriNeto/godri) browser. Work in progress: none of these is the final logo. Each `rodada-NN` folder is one round, with images and the scripts that generate them.*

## Rodadas

| Rodada | Descrição | Prancha |
| --- | --- | --- |
| [01](rodada-01/) | Cinco propostas do símbolo G com o nome: pixel, selo, tinta lisa, disco e um bit. | <img src="rodada-01/pranchas/todas.png" alt="Prancha da rodada 01" width="420"> |
| [02](rodada-02/) | Cinco combinações do símbolo G com o nome em texto ou em koi. | <img src="rodada-02/todas.png" alt="Prancha da rodada 02" width="420"> |
| [03](rodada-03/) | Doze variações em pixel art com um só tamanho de pixel. | <img src="rodada-03/todas-1.png" alt="Prancha da rodada 03" width="420"><br><img src="rodada-03/todas-2.png" alt="Prancha da rodada 03" width="420"> |
| [04](rodada-04/) | Nova versão das doze variações em pixel art. | <img src="rodada-04/todas-1.png" alt="Prancha da rodada 04" width="420"><br><img src="rodada-04/todas-2.png" alt="Prancha da rodada 04" width="420"> |
| [05](rodada-05/) | O nome formado por koi: dez grandes, cardume pequeno e koi borboleta. | <img src="rodada-05/todas.png" alt="Prancha da rodada 05" width="420"> |
| [06](rodada-06/) | Rodada 3 com um vão de fundo onde um peixe encosta no outro. | <img src="rodada-06/todas.png" alt="Prancha da rodada 06" width="420"> |
| [07](rodada-07/) | Cada koi é desenhado inteiro, num caminho e numa camada próprios. | <img src="rodada-07/prancha.png" alt="Prancha da rodada 07" width="420"> |
| [08](rodada-08/) | Primeiro a letra em traço único, depois cada traço vira um koi. | <img src="rodada-08/prancha.png" alt="Prancha da rodada 08" width="420"> |
| [09](rodada-09/) | Letras feitas com o mesmo motor e a mesma grade de pixel do ícone do navegador. | <img src="rodada-09/prancha.png" alt="Prancha da rodada 09" width="420"> |
| [10](rodada-10/) | Versão B da rodada 3 com os peixes separados nos encontros. | <img src="rodada-10/prancha.png" alt="Prancha da rodada 10" width="420"> |
| [11](rodada-11/) | Dez variações em uma cor. | <img src="rodada-11/todas-1.png" alt="Prancha da rodada 11" width="420"><br><img src="rodada-11/todas-2.png" alt="Prancha da rodada 11" width="420"> |
| [12](rodada-12/) | Trinta variações em seis temas, com comparação e pesquisa. A prancha mostra as finalistas, não a logo final. [Pesquisa](rodada-12/pesquisa/inspiracoes.md) e [comparação](rodada-12/comparacao/decisao.md). | <img src="rodada-12/comparacao/finalistas.png" alt="Prancha de finalistas da rodada 12" width="420"> |

A pasta [`originais/`](originais/) guarda o ícone atual do navegador, usado como referência.

## Como gerar

Cada script roda de dentro da própria pasta, por exemplo `python -B build_v5.py`. Ele sobrescreve as imagens da pasta.

- Python com Pillow, numpy, OpenCV, CairoSVG e SciPy.
- As rodadas 05 e 08 rodam sozinhas.
- As demais precisam do repositório [godri](https://github.com/DanielGodriNeto/godri), direta ou indiretamente. O padrão é um clone em `godri`, ao lado de `godri-logos`. Para outro local, defina `GODRI_DIR`.
- Algumas rodadas leem arquivos de rodadas anteriores. Mantenha a estrutura de pastas.
- Os rótulos das pranchas usam a fonte Bahnschrift, que vem com o Windows.
- A rodada 12 tem um gerador em cada subpasta. `comparacao/gerar.py` monta a comparação. Alguns rótulos em japonês usam a fonte Yu Gothic, do Windows.
- As imagens de referência da pesquisa têm créditos em [LICENCAS.md](rodada-12/pesquisa/imagens/LICENCAS.md). Sem licença livre clara, fica só o link.
