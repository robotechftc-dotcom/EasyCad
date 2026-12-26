<p align="center"><img src="docs/logo.png" alt="Robotech FTC 26914" width="140"></p>

<h1 align="center">EasyCad</h1>

<p align="center">Engrenagens, polias, correias e alívio de peso no <b>Autodesk Fusion</b>, no <b>Onshape</b> e no <b>SolidWorks</b>, sem desenhar dente por dente.<br>Grátis, feito pela equipe <b>Robotech FTC 26914</b> para equipes de FTC e FRC.</p>

<p align="center">🌐 <b>Português</b> · <a href="README.en.md">English</a> · <a href="README.es.md">Español</a></p>

---

## Escolha o seu CAD

| CAD | Como instalar | Situação |
| --- | --- | --- |
| **Autodesk Fusion** (Windows) | [⬇️ Baixar em português](https://github.com/WinTechLib/EasyCad/raw/main/downloads/EasyCad-pt-BR.zip) e seguir [os passos abaixo](#1-baixar) | Versão 1.1. Já criou peças no Fusion |
| **Onshape** (no navegador: Windows, Mac, Linux e Chromebook) | [Guia de instalação do Onshape](onshape/README.md). Não precisa instalar nada no computador | Versão 1.0. Geometria testada no Onshape |
| **SolidWorks** 2019 ou mais novo (Windows) | [Guia de instalação do SolidWorks](solidworks/README.md) | Versão 1.0 **experimental**: ainda não foi testada dentro do SolidWorks |

As ferramentas são as mesmas nos três, com uma exceção: o **sem-fim** não existe na versão do SolidWorks. No Onshape e no SolidWorks, as janelas estão só em português.

---

## O que é

O EasyCad é um **add-in**: um programa pequeno que coloca ferramentas novas dentro do seu CAD. Você clica na peça que quer, digita os números (dentes, furo, espessura) e ela aparece pronta em 3D.

<p align="center">
<img src="docs/imagens/janela-pt.png" width="240" alt="Janela do EasyCad com as ferramentas">
&nbsp;&nbsp;
<img src="docs/imagens/calculadora-pt.png" width="240" alt="Calculadora de distância entre centros">
</p>
<p align="center"><i>No Fusion: à esquerda, a janela onde você escolhe a ferramenta; à direita, a calculadora de distância entre centros.</i></p>

## Instalar no Fusion

Usa Onshape ou SolidWorks? Siga o guia do [Onshape](onshape/README.md) ou do [SolidWorks](solidworks/README.md).

**Você precisa de:** um computador com **Windows** e o **Autodesk Fusion** instalado (serve a versão pessoal, educacional ou comercial). Não precisa saber programar.

### 1. Baixar

Clique no seu idioma. O download começa na hora:

| Idioma | Download |
| --- | --- |
| 🇧🇷 **Português** | [⬇️ EasyCad-pt-BR.zip](https://github.com/WinTechLib/EasyCad/raw/main/downloads/EasyCad-pt-BR.zip) |
| 🇺🇸 English | [⬇️ EasyCad-en.zip](https://github.com/WinTechLib/EasyCad/raw/main/downloads/EasyCad-en.zip) |
| 🇪🇸 Español | [⬇️ EasyCad-es.zip](https://github.com/WinTechLib/EasyCad/raw/main/downloads/EasyCad-es.zip) |

Baixe **só um**: é o mesmo programa, só muda o idioma. Não use o botão verde "Code" do GitHub, que baixa o projeto inteiro.

### 2. Instalar

1. **Extraia o ZIP.** Clique com o botão direito no arquivo baixado → **Extrair tudo**. Vai aparecer uma pasta chamada **`EasyCad`**.
2. **Guarde a pasta** `EasyCad` num lugar fixo, como *Documentos*. Se você mudar ou apagar a pasta depois, o add-in para de abrir. Evite pastas do OneDrive.
3. **Abra o Fusion** e vá em **Utilitários → Scripts e Add-Ins** (ou aperte `Shift + S`).
4. Clique no **+** e escolha a opção de adicionar um script ou add-in **do dispositivo**. Selecione a pasta **`EasyCad`**, aquela que tem o arquivo `EasyCad.py` dentro.
5. Encontre **EasyCad** na lista, **execute** e ative **Executar na inicialização**, para ele abrir sempre junto com o Fusion.

✅ **Deu certo se** o botão **EasyCad** (uma engrenagem) apareceu na aba **Sólido**.

> Os nomes dos botões mudam um pouco conforme a versão e o idioma do Fusion. Se a sua não tiver o **+**, copie a pasta `EasyCad` para `%APPDATA%\Autodesk\Autodesk Fusion 360\API\AddIns\`, reinicie o Fusion e siga do passo 5.

### 3. Criar a primeira peça

1. Abra um projeto novo no Fusion.
2. Na aba **Sólido**, clique em **EasyCad**. A janela abre no lado direito.
3. Clique na imagem da **engrenagem cilíndrica**.
4. Deixe os valores que já vêm preenchidos e clique em **OK**.

Pronto, a engrenagem aparece no centro do projeto. Para mudar de lugar, use o comando **Mover** do Fusion.

> **Lembre:** duas engrenagens só encaixam se tiverem o **mesmo módulo**. Todas as medidas são em milímetros.

## Ferramentas

| | Ferramenta | Para que serve |
| :---: | --- | --- |
| <img src="docs/imagens/icone-spur.png" width="90" alt=""> | **Engrenagem Cilíndrica** | A engrenagem comum, de dentes retos |
| <img src="docs/imagens/icone-herringbone.png" width="90" alt=""> | **Engrenagem Espinha de Peixe** | Dentes em V. Para um par, crie uma normal e outra **Espelhada** |
| <img src="docs/imagens/icone-bevel.png" width="90" alt=""> | **Engrenagem Cônica (90°)** | Par para virar o movimento em 90° |
| <img src="docs/imagens/icone-worm.png" width="90" alt=""> | **Engrenagem Sem-fim** | Sem-fim e coroa, para muita redução em pouco espaço |
| <img src="docs/imagens/icone-pulley.png" width="90" alt=""> | **Polia Sincronizadora** | Polia dentada GT, HTD ou XL, com borda opcional |
| <img src="docs/imagens/icone-belt.png" width="90" alt=""> | **Gerador de correias** | A correia montada em volta de duas polias, e a distância entre elas |
| <img src="docs/imagens/icone-belt_tpu.png" width="90" alt=""> | **Correia personalizada (TPU)** | Correia redonda para imprimir em TPU |
| <img src="docs/imagens/icone-lattice.png" width="90" alt=""> | **Treliça de Alívio** | Recorta uma face plana para deixar a peça mais leve |
| <img src="docs/imagens/icone-calc.png" width="90" alt=""> | **Distância entre centros** | Calcula a que distância ficam os eixos, com peças REV e goBILDA. Só calcula, não cria peça |

No Fusion, cada peça sai como um **componente** separado e com o histórico agrupado, para o projeto não virar bagunça.

O que cada campo faz está no **[guia de uso completo](docs/guia-de-uso.md)**.

## Qual furo escolher

| Furo | Quando usar |
| --- | --- |
| Redondo | Eixo redondo ou parafuso: você digita o diâmetro |
| Hexagonal 5 mm | Eixo sextavado de 5 mm (REV FTC) |
| Hexagonal 7 mm | Sextavado de 7 mm |
| Hexagonal 3/8" ou 1/2" | Eixos sextavados em polegada, comuns na FRC |
| REX 8 mm | Eixo REX de 8 mm da goBILDA |
| Hub goBILDA | Centro de 14 mm e 4 furos em quadrado de 16 mm, para parafusar peças goBILDA |

**Ficou apertado ou solto na impressora 3D?** Use o campo **Folga do Furo**: `0,2` deixa mais solto e `-0,2` mais apertado. Imprima uma peça de teste antes da definitiva. Para o parafuso abrir a própria rosca, veja [como fazer no guia](docs/guia-de-uso.md#folga-do-furo).

## Problemas comuns no Fusion

| O que acontece | Como resolver |
| --- | --- |
| O EasyCad não aparece na lista | Confira se você extraiu o ZIP e escolheu a pasta que tem o `EasyCad.py` dentro |
| Está na lista, mas o botão não aparece | Execute o EasyCad em Scripts e Add-Ins e olhe a aba **Sólido**, com um projeto aberto |
| Sumiu depois de fechar o Fusion | Ative **Executar na inicialização** |
| Parou de funcionar de repente | A pasta `EasyCad` foi movida ou apagada. Adicione de novo |
| "Furo grande demais" | Diminua o furo ou aumente os dentes |
| "Os dentes não dão" na correia | Use pelo menos o número de dentes que a janela mostra |
| Saiu só um desenho, sem volume | A espessura ou a largura está em 0 |

Não resolveu? [Abra uma issue](../../issues) contando qual ferramenta usou, o que digitou e com um print do erro.

## Atualizar ou remover no Fusion

- **Atualizar ou trocar de idioma:** em Scripts e Add-Ins, pare o EasyCad. Feche o Fusion, substitua a pasta `EasyCad` antiga pela nova e abra de novo.
- **Remover:** pare o EasyCad, desative **Executar na inicialização** e apague a pasta.

O que mudou em cada versão está no [histórico de versões](CHANGELOG.md).

## Antes de fabricar

- Confira a peça no CAD antes de imprimir ou usinar.
- As medidas das correias e do perfil XL são nominais. Imprima um pedaço de teste e compare com a sua correia.
- No Fusion, as versões em inglês e espanhol têm o mesmo código, mas ainda não foram testadas dentro do Fusion.

## Para quem programa

O código do Fusion está em `EasyCad/` (português), `languages/en/EasyCad/` e `languages/es/EasyCad/`. Os ZIPs de `downloads/` são cópias dessas pastas. Uma mudança precisa ser feita nas três.

- **Onshape:** `onshape/EasyCad-Onshape.fs`, em FeatureScript, tudo num arquivo só.
- **SolidWorks:** `solidworks/`, em C#. Para compilar, veja [`COMPILAR.txt`](solidworks/COMPILAR.txt).

## Licença, créditos e condições de uso

O EasyCad nasceu do [FusionKit](https://github.com/000ZJM000/FusionKit), de Jeremy (MIT). O código é licenciado sob **MIT** (veja [`LICENSE`](LICENSE) e a pasta [`EasyCad/licenses`](EasyCad/licenses)). Cada componente de terceiros mantém a sua própria licença.

### Créditos

| Componente | Origem | Licença |
| --- | --- | --- |
| Base do add-in (engrenagens cilíndrica e cônica, sem-fim, polia, treliça) | [FusionKit](https://github.com/000ZJM000/FusionKit), de Jeremy | MIT |
| Gerador de engrenagem cônica | Crédito a R. Marchese (indicado no FusionKit original) | conforme o FusionKit |
| Treliça de Alívio: biblioteca pyclipper 1.4.0 | Ratajc, Treyer, Chalton | MIT |
| Treliça de Alívio: biblioteca Clipper 6.4.2 (dentro do pyclipper) | Angus Johnson | Boost Software License 1.0 |
| Tradução, integração EasyCad, furo hexagonal, espinha de peixe, flange, polia XL, furos novos e folga, correias, calculadora e janela nova | Robotech FTC 26914 | MIT |
| Treliça no SolidWorks: biblioteca Clipper2 | Angus Johnson | Boost Software License 1.0 |
| Versões para Onshape e SolidWorks | Robotech FTC 26914 | MIT |

Os textos completos estão em `EasyCad/licenses/` e em `EasyCad/tools/lattice/_vendor/THIRD_PARTY_NOTICES.txt`.

### Condições de uso

Pedimos a quem usar, copiar ou adaptar o EasyCad:

1. **Mantenha os créditos e a licença.** Ao redistribuir, inclua o `LICENSE`, a pasta `licenses/` e os avisos de direitos autorais, como a licença MIT exige.
2. **Cite a fonte.** Se publicar uma versão sua, diga que ela é baseada no EasyCad da Robotech FTC 26914 e no FusionKit, e com link para este repositório.
3. **Indique o que mudou.** Descreva as alterações no seu `CHANGELOG`, para ninguém confundir a sua versão com a original.
4. **Use outro nome e outra logo em versões modificadas.** O nome "EasyCad" e a logo da Robotech FTC 26914 identificam a versão original da equipe.
5. **Sem garantia.** O add-in é oferecido "como está". Confira sempre as peças no CAD antes de imprimir ou usinar.

Para parcerias, dúvidas ou pedidos de autorização, abra uma [issue](../../issues) neste repositório.
