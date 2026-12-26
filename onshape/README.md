# EasyCad para Onshape

🌐 **Português** · [English](README.en.md) · [Español](README.es.md) · [Voltar à página do EasyCad](../README.md)

O EasyCad funciona dentro do Onshape, no navegador. Serve em Windows, Mac, Linux e Chromebook, e você não instala nada no computador: copia um código e cola num documento seu.

**Você precisa de:** uma conta no [Onshape](https://www.onshape.com). Não precisa saber programar.

## 1. Copiar o código

1. Abra o **[código do EasyCad](https://github.com/WinTechLib/EasyCad/raw/main/onshape/EasyCad-Onshape.fs)**. Vai aparecer uma página só de texto.
2. Aperte `Ctrl + A` para selecionar tudo e `Ctrl + C` para copiar. No Mac, use `Cmd`.

## 2. Colar no Onshape

1. No Onshape, clique em **Create → Document** e dê o nome **EasyCad**.
2. No canto inferior esquerdo, clique no **+** e escolha **Create Feature Studio**.
3. Clique dentro da área de código, aperte `Ctrl + A` e depois `Ctrl + V`. O código colado precisa **substituir tudo** o que estava lá.
4. Clique em **Commit**, no topo.

## 3. Usar

1. Abra a aba **Part Studio 1**, na parte de baixo da tela.
2. No fim da barra de ferramentas, clique no ícone **`{}`** com uma setinha. As 9 ferramentas do EasyCad aparecem na lista.
3. Escolha **Engrenagem Cilindrica (EasyCad)**, deixe os valores que já vêm preenchidos e confirme no **✓**.

✅ **Deu certo se** a engrenagem apareceu no centro da tela.

> **Medidas em polegadas?** Mude as unidades do documento para **milímetro**, no menu do documento, em **Workspace units**.

Para mudar uma peça depois, dê dois cliques nela na lista de features, à esquerda. Troque os dentes ou o furo e ela se refaz.

## 4. Usar em outros documentos

1. No documento EasyCad, clique em **Create version** e dê um nome, como `EasyCad 1.0`.
2. No outro documento, abra o Part Studio e clique no botão de **adicionar custom features**, no fim da barra.
3. Em **Other documents**, procure o seu documento **EasyCad** e clique nas ferramentas. Elas ficam na barra.

## Ferramentas

| Ferramenta | Para que serve |
| --- | --- |
| Engrenagem Cilindrica | Dentes retos: módulo 0,75 (REV), 0,8 (goBILDA e REV), 1, 20DP ou personalizado |
| Engrenagem Espinha de Peixe | Dentes em V. Para um par, crie uma normal e outra **Espelhada** |
| Engrenagem Conica 90 | Pinhão e coroa já engrenados, com furos separados |
| Engrenagem Sem-fim | Sem-fim e coroa, para muita redução |
| Polia Sincronizadora | GT2, HTD ou XL, com flanges opcionais |
| Gerador de Correias | Correia em volta de duas polias. Mostra a distância e marca os dois centros |
| Correia Personalizada TPU | Correia redonda para imprimir em TPU |
| Distancia entre Centros | Engrenagem, correia ou corrente, com peças REV e goBILDA |
| Trelica de Alivio | Recorta uma face plana, com 14 padrões |

Os nomes aparecem sem acento porque o Onshape não aceita acentos neles.

**Correia com polias:** crie primeiro o **Gerador de Correias**. Depois crie cada **Polia Sincronizadora**, com o mesmo perfil e os mesmos dentes, e no campo **Centro** clique num dos pontos marcados pela correia. Os dentes já saem alinhados.

**Furos e folga:** são os mesmos do Fusion. Veja a [tabela de furos](../README.md#qual-furo-escolher).

## Problemas comuns

| O que acontece | Como resolver |
| --- | --- |
| O ícone `{}` não aparece | Confira se você clicou em **Commit**. Se a janela estiver estreita, aumente, porque o ícone fica no fim da barra |
| O código mostra erro depois de colar | Apague tudo e cole de novo. A primeira linha tem que ser `FeatureScript 3149;` e só pode aparecer uma vez |
| As ferramentas não aparecem em outro documento | A lista só mostra o que está numa **versão** salva. Faça o passo 4 |
| "O furo não cabe" | Diminua o furo ou aumente os dentes |

Não resolveu? [Abra uma issue](https://github.com/WinTechLib/EasyCad/issues) com um print da tela inteira.

## Atualizar

Copie o código novo, cole por cima do antigo no mesmo Feature Studio e clique em **Commit**. Para a mudança chegar aos outros documentos, crie outra versão e atualize a referência neles.

## O que foi testado

A geometria foi testada no Onshape: medidas comparadas com a versão do Fusion, pares engrenados sem invasão e os 14 padrões da treliça. As janelas da engrenagem cilíndrica, da polia e do gerador de correias foram usadas na tela; as das outras ferramentas, ainda não. Confira a peça e imprima um teste antes de fabricar.

Em relação ao Fusion, a treliça não tem exportação DXF/SVG, porcentagem de alívio nem modelos prontos.
