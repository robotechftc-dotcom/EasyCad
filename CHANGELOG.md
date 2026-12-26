# Histórico de versões

## EasyCad para Onshape 1.0

- Primeira versão para o Onshape, num arquivo só, com [guia de instalação](onshape/README.md).
- 9 ferramentas: engrenagens cilíndrica, espinha de peixe, cônica 90° e sem-fim, polia, gerador de correias, correia TPU, distância entre centros e treliça de alívio com 14 padrões.
- A peça pode ser editada depois: mude os dentes e ela se refaz.
- O gerador de correias marca o centro das duas polias, e a polia pode ser criada direto nesses pontos, com os dentes alinhados.
- Correção: engrenagens com mais de uns 104 dentes eram recusadas por engano.
- Ficou de fora da treliça: exportar DXF/SVG, escolher a porcentagem de alívio e os modelos prontos.

## EasyCad para SolidWorks 1.0 (experimental)

- Primeira versão para o SolidWorks 2019 ou mais novo, com [guia de instalação](solidworks/README.md).
- 8 ferramentas, as mesmas do Fusion menos o sem-fim.
- **Ainda não foi testada dentro do SolidWorks.** Cálculos, sólidos e comandos foram testados fora dele, com um simulador.

## EasyCad 1.1

### Novas ferramentas
- **Gerador de correias:** cria a correia 3D em volta de duas polias (GT2 2/3 mm, HTD 3M/5M, XL), com largura ajustável (0 = só o desenho), distância entre centros na tela e aviso com o mínimo de dentes quando não dá.
- **Correia personalizada (TPU):** correia redonda em sólido para impressão 3D, com largura e folga nos dentes.
- **Distância entre centros:** calculadora de engrenagem, polia e correia ou corrente para REV (FTC e FRC), goBILDA e sistema "Personalizado" (XL). Inclui RT25 da REV FRC e GT2 2 mm da goBILDA.

### Furos
- Novos: Hexagonal 3/8", Hexagonal 1/2", REX 8 mm e Hub goBILDA (só é feito se couber).
- **Folga do furo** de -2 a +2 mm: positiva solta, negativa aperta (para o parafuso abrir rosca).

### Organização no Fusion
- Cada geração vira um componente próprio e um grupo no histórico, com o mesmo nome. A Treliça de Alívio não cria componente: o que ela faz é nomeado e agrupado.
- Documento do tipo "Peça": a peça é criada sem componente, com aviso.

### Interface
- Janela nova, no canto direito, com os grupos Engrenagens, Polias e correias, Alívio e Calculadora.
- Cada ferramenta tem uma imagem de exemplo; clicar nela abre a ferramenta.
- Nova logo (engrenagem) no botão.

### Treliça de Alívio
- Parede, borda e furos redondos saem na medida digitada (a limitação ligada à fresa foi retirada).
- A junção de um furo solto sai do centro dele, reta (horizontal ou vertical), para o lado mais perto.
- Ajustes salvos com a regra antiga da fresa voltam aos valores padrão.

### Correções e avisos
- Correção: a coroa cônica falhava ao fazer o furo central.
- Atenção: como cada polia fica num componente novo, a opção de substituir o esboço anterior não troca mais a polia já criada.

## EasyCad 1.0
- Add-in único para o Autodesk Fusion (Windows) com botão da Robotech e janela de escolha da ferramenta.
- Interface em português, inglês e espanhol (base: FusionKit, de Jeremy).
- Engrenagem Cilíndrica em sólido: espessura, furo (redondo, hexagonal 5 mm ou 7 mm) e raios na tela.
- Engrenagem Espinha de Peixe (hélices opostas em V), com opção espelhada.
- Engrenagem Cônica com furo separado para pinhão e coroa.
- Polia Sincronizadora em sólido: espessura, furos, flange opcional (1,5 mm, chanfro interno de 1,3 mm) e correia XL.
- Peças criadas na origem, no plano XY (sem seleção de ponto ou plano).
