# Guia de uso do EasyCad

🌐 **Português** · [English](user-guide.en.md) · [Español](guia-de-uso.es.md)

Todos os comprimentos estão em **mm**. As peças são criadas na **origem, no plano XY**; depois use **Mover** para posicionar. Todas as janelas têm uma caixa **Raios (mm)** que atualiza enquanto você digita.

## Como abrir uma ferramenta

1. Aba **Sólido** → botão **EasyCad** (logo da Robotech).
2. Marque a ferramenta na lista e clique em **Abrir**.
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
| Furo Central | Sem furo, Redondo (diâmetro livre), Hexagonal 5 mm ou Hexagonal 7 mm |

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

## Furo hexagonal

Hexágono de 5 ou 7 mm **entre faces**, ponta para cima, com um círculo de Ø0,8 mm em cada vértice. O furo precisa caber no raiz da peça: a janela avisa se ficar grande demais.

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
