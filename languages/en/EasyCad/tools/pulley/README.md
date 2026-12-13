# Gerador de Polia Sincronizadora

**Jeremy · 0.8.0 (V2) · Windows e macOS**

Gera um esboço fechado de polia sincronizadora no Autodesk Fusion. O GT usa um canal conjugado teórico baseado nas dimensões originais do dente da correia. O HTD fornece um modelo nominal de referência.

| Família | Tamanhos | Modelo |
| --- | --- | --- |
| GT | 2GT, 3GT, 5GT | Canais conjugados teóricos com folga de usinagem zero |
| HTD | 2M, 3M, 5M, 8M, 14M, 20M | Dimensões nominais com linhas tangentes e arcos |
| HTD personalizado | Passo definido pelo usuário | Escalado a partir das dimensões de referência do 5M |

## Instalar e gerar

1. No Fusion, abra **Utilitários → Scripts e Add-Ins** (`Shift+S`). Em **Add-Ins**, adicione a pasta que contém `TimingPulleyGenerator.manifest` e execute.
2. Abra **Polia Sincronizadora** em **Sólido → Criar** ou **Esboço → Criar**. Escolha a família de perfil, o tamanho e o número de dentes.
3. Se quiser, escolha um esboço, face ou plano de construção e um ponto central. O padrão usa o esboço ativo ou o plano XY e sua origem.
4. Revise as dimensões na aba **Resultados** e gere o perfil. A geometria de construção opcional inclui os círculos primitivo, de raiz e externo, a largura nominal de abertura do canal e a linha de centro do canal.
5. Por padrão, esboços existentes de mesmo nome são mantidos e o novo recebe um nome incrementado. Com a substituição ativada, o FusionKit remove o esboço anterior só depois que o novo perfil for criado com sucesso. Em um esboço existente, só as curvas novas são fixadas.

## Geometria GT e amostragem

A geometria usa as dimensões separadas do dente da correia 2GT, 3GT e 5GT do catálogo Gates Unitta (páginas impressas 46, 50 e 54), junto com o método do envelope de rolamento da patente da Gates. Aqui 2, 3 e 5 indicam o passo em milímetros. As gerações de produto GT são designações separadas. [Catálogo Gates Unitta](https://www.unitta.co.jp/data/support/pdf/cat-b02-14/cat-b01-20_P014_087.pdf) · [US4515577A](https://patents.google.com/patent/US4515577A/en)

| Tamanho | Passo | Raio de pé R1 | Arco do flanco R2 | Arco do topo R3 | Largura do topo b | Altura do dente h | Diferencial da linha primitiva |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2GT | 2 | 0,15 | 1,00 | 0,555 | 0,40 | 0,75 | 0,254 |
| 3GT | 3 | 0,25 | 1,52 | 0,850 | 0,61 | 1,14 | 0,381 |
| 5GT | 5 | 0,51 | 2,54 | 1,370 | 1,03 | 1,93 | 0,5715 |

As dimensões da tabela estão em mm e descrevem a correia. O diâmetro primitivo é `Dp = p × z / π` e o diâmetro externo é `Do = Dp − 2 × PLD`. Para achar o canal, role a linha primitiva da correia sobre o círculo primitivo da polia sem deslizamento e resolva o envelope traçado pelo dente da correia.

Com `R = pz/(2π)`, `u = PLD` e o contorno da correia `(x(a), d(a))`, onde d é positivo em direção ao centro da polia, a posição e a condição de envelope são:

~~~text
Q(a,t) = Rot(t) · (x(a) + R·t, R − u − d(a))
det(∂Q/∂a, ∂Q/∂t) = 0
t = [−(u+d)·d′/x′ − x] / R
~~~

Para um arco de origem `(cx+r cos a, cd+r sin a)`, `t = [(u+cd) cot a − cx] / R`. O solucionador remove ramos ocultos e ajusta NURBS cúbicas com tangentes analíticas nas extremidades. O erro máximo combina o erro teórico curva-corda e o erro spline-corda. Veja [gt.py](lib/tpg/gt.py) e [spline.py](lib/tpg/spline.py).

| Modo de amostragem GT | Comportamento |
| --- | --- |
| Automático por Limite de Erro | Adapta o número de amostras ao limite pedido (padrão 0,001 mm). |
| Pontos Fixos por Dente | Usa um número ímpar entre 9 e 513, incluindo as duas extremidades e o fundo do canal, e informa o erro resultante. |

**Curvas GT Suaves** vem ativado por padrão. Escreve NURBS cúbicas fixas, contínuas C2, dentro de cada ramo suave, preservando as junções reais entre ramos e os arcos externos exatos. Isso reduz os elementos do esboço e evita paredes de extrusão facetadas pelos pontos amostrados. Se a criação suave falhar, a operação é desfeita. Desative a opção para usar polilinhas.

O solucionador rejeita perfis com rebaixo ou larguras de topo inválidas. Com 12–400 dentes, a varredura original rejeitou 3GT com 12–13 dentes e 5GT com 12–17 dentes. Este modelo não inclui tolerâncias de produção, deflexão da correia nem tensão de instalação. Os perfis nominais HTD são fornecidos como referência dimensional.

## Verificar offline

~~~powershell
python -B tests/test_geometry.py
python -B tests/test_dryrun.py
python -B -m unittest discover -s tests -p "test_*.py"
~~~

Os testes verificam tangência e fechamento do perfil, envelope GT e erro da spline, entradas numéricas e a escrita do esboço com stubs da API do Fusion. (Escritos para os textos originais em inglês; alguns podem acusar diferenças de texto nesta versão traduzida.) Veja as [notas de versão](CHANGELOG.md) e a [licença MIT](LICENSE).
