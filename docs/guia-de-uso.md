# Guia de uso do EasyCad

🌐 **Português** · [English](user-guide.en.md) · [Español](guia-de-uso.es.md)

> Este guia é da versão para **Fusion**. Para as outras, veja [Onshape](../onshape/README.md) e [SolidWorks](../solidworks/README.md).

Todos os comprimentos estão em **mm**. As peças são criadas na **origem, no plano XY**; depois use **Mover** para posicionar. Todas as janelas têm uma caixa **Raios (mm)** que atualiza enquanto você digita.

## Como abrir uma ferramenta

1. Aba **Sólido** → botão **EasyCad** (uma engrenagem).
2. Na janela à direita, clique na imagem da ferramenta.
3. Preencha os campos e clique em **OK**.

## Engrenagem Cilíndrica

| Campo | Para que serve |
| --- | --- |
| Módulo (m) | Tamanho do dente. Duas engrenagens que engrenam precisam do mesmo módulo |
| Dentes (z) | Número de dentes |
| Ângulo de Pressão (α) | Padrão 20° |
| Coeficiente de Deslocamento de Perfil (x) | Corrige dentes pequenos (padrão 0) |
| Folga entre Dentes (j) | Folga para engrenar sem travar |
| Coef. de Addendum (ha*) / Folga no Pé (c*) | Altura do dente acima e abaixo do primitivo |
| Raio do Pé (Rf) / do Topo (Rt) | Arredondamentos |
| Espessura | Largura da engrenagem (0 cria só o esboço) |
| Furo Central | Veja a seção **Furos** (com **Folga do Furo**) |

**Distância entre eixos** de um par: `m × (z1 + z2) / 2`.

## Engrenagem Espinha de Peixe

Mesmos campos da cilíndrica, mais:

- **Ângulo da Hélice (β):** inclinação dos dentes (padrão 20°).
- **Espelhada (mão oposta):** inverte o sentido da hélice.

Para formar um par: crie uma engrenagem normal e outra **espelhada**, com os mesmos dados. Depois gire uma delas até os dentes encaixarem.

## Engrenagem Cônica (90°)

Cria pinhão e coroa já engrenados, com eixos a 90°.

- **Módulo**, **Dentes do Pinhão (z1)** e **da Coroa (z2)**.
- **Largura da Face (b):** precisa ser menor que a distância do cone (Re), mostrada na caixa Raios.
- **Furo do Pinhão** e **Furo da Coroa:** escolhidos separadamente, com as mesmas opções de furo.

## Polia Sincronizadora

1. Aba **Básico:** escolha **Família de Perfil** (GT, HTD ou XL), **Tamanho** e **Dentes**.
2. Defina **Espessura** (largura da parte dentada), **Furo Central** e, se quiser, marque **Com borda (flange) nos dois lados**.
3. As abas **Canal**, **Saída** e **Resultados** têm ajustes finos e um resumo do cálculo.

Flange: 1,5 mm de espessura cada lado, Ø externo da polia + 4 mm, com chanfro interno de 1,3 mm. O flange é somado **por fora** da espessura informada.

Perfil **XL**: passo 5,08 mm, canal trapezoidal. As medidas são nominais de referência; confira com o desenho da sua correia.

## Furos

| Furo | Medida |
| --- | --- |
| Redondo | Diâmetro que você digitar |
| Hexagonal 5 mm, 7 mm, 3/8", 1/2" | Medida **entre faces**, ponta para cima, círculo de Ø0,8 mm em cada vértice |
| REX 8 mm | Sextavado de 7 mm entre faces com os cantos num círculo de 8 mm |
| Hub goBILDA | Centro de 14 mm + 4 furos de 4,15 mm num quadrado de 16 mm |

O furo precisa caber dentro da raiz da peça; a janela avisa se ficar grande demais.

### Folga do furo

- Positiva deixa o furo mais solto; negativa aperta. Limite: -2 a +2 mm.
- Vale para o diâmetro inteiro (ou de face a face), **não** para cada lado.
- **Rosca:** no padrão Hub, -0,85 mm deixa os 4 furos com 3,3 mm, para o parafuso M4 abrir a própria rosca. O furo central de 14 mm não diminui. A rosca não é desenhada.
- Cada impressora é diferente: imprima uma peça de teste antes.

## Gerador de correias

Cria a correia no formato que ela fica montada em duas polias.

| Campo | Para que serve |
| --- | --- |
| Perfil | GT2 2 mm, GT2 3 mm, HTD 3M, HTD 5M ou XL |
| Dentes da polia 1 e 2 | De 10 a 200 |
| Dentes da correia | Até 400. Se não der para as polias, a janela avisa o mínimo |
| Largura da correia | Padrão 9 mm; mínimo 2 mm. 0 cria só o desenho |

A janela mostra a **distância entre centros** enquanto você digita.

## Correia personalizada (TPU)

Anel dentado redondo para imprimir em TPU.

| Campo | Para que serve |
| --- | --- |
| Perfil | Os mesmos do gerador |
| Dentes da correia | De 20 a 400 |
| Largura | Padrão 9 mm; mínimo 2 mm |
| Folga nos dentes | Afina os dentes para encaixar na polia (padrão 0,15 mm) |

## Distância entre centros

Escolha o sistema, o tipo de transmissão, a peça e os dentes. Aceita números inteiros de 8 a 500.

| Sistema | Engrenagem | Correia | Corrente |
| --- | --- | --- | --- |
| REV (FTC) | MOD 0,75 (plástico) e 0,8 (metal) | GT2 3 mm | #25 |
| REV (FRC) | 20DP | HTD 5M, GT2 3 mm, RT25 (0,25 in) | #25 e #35 |
| goBILDA | MOD 0,8 | HTD 5M, HTD 3M, GT2 2 mm | 8 mm |
| Personalizado | | XL (5,08 mm) | |

## Engrenagem Sem-fim e Treliça de Alívio

**Sem-fim:** veja o guia em `EasyCad/tools/worm/README.md` (modos Conjunto, Somente Coroa e Somente Sem-fim).

**Treliça de Alívio:** selecione uma face plana, escolha o tipo de ramificação, defina as áreas protegidas, veja a prévia e gere.

## Problemas comuns

| Sintoma | O que fazer |
| --- | --- |
| Botão EasyCad não aparece | Confirme que o add-in está em **Executar** (Shift+S → Add-Ins) |
| Aparece painel duplicado | Pare as ferramentas antigas do FusionKit e desmarque **Executar na inicialização** |
| "Furo grande demais" | Reduza o furo ou aumente os dentes/módulo |
| Hélice da espinha de peixe com a mão errada | Marque/desmarque **Espelhada** |
| Erro ao gerar | Tire print da mensagem e abra uma issue |
