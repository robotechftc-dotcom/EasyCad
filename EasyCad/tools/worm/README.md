# Gerador de Engrenagem Sem-fim

**Jeremy · 1.1.0 · Windows e macOS**

Gera sem-fins cilíndricos e coroas conjugadas no Autodesk Fusion, com a geometria das normas GB/T 10085-2018 e GB/T 10087-2018. Crie cada sólido separadamente ou posicione os dois em eixos cruzados a 90°. Em documentos que aceitam montagem, o add-in também cria juntas rotativas e um vínculo de movimento baseado na relação de transmissão.

## Instalar e usar

1. No Fusion, abra um design e pressione **Shift+S**. Selecione **Add-Ins** e adicione a pasta `WormGearGenerator`, que contém o manifest.
2. Clique em **Executar** para abrir a janela. Use **Sólido → Criar → Gerador de Engrenagem Sem-fim** para abri-la de novo.
3. Escolha **Conjunto**, **Somente Sem-fim** ou **Somente Coroa**. Selecione ZA ou ZN, o sentido da hélice e a qualidade do loft.
4. Informe módulo, entradas do sem-fim, dentes da coroa e fator de diâmetro. Especifique o deslocamento de perfil ou a distância entre centros. Revise **Verificações de Projeto e Parâmetros da Transmissão** antes de gerar.
5. Para um conjunto móvel, arraste o sem-fim ou anime o vínculo de movimento pelo Navegador. Em um design de Peça, o add-in posiciona os sólidos dentro do componente raiz. Designs de Montagem ou Híbridos aceitam componentes separados e juntas.

Mantenha a pasta, o manifest, o arquivo principal, as bibliotecas e os recursos juntos.

## Parâmetros

| Campo | Significado |
| --- | --- |
| Perfil do Sem-fim | ZA usa perfil axial reto com ângulo de pressão axial padrão de 20°. ZN usa perfil normal reto com ângulo de pressão normal padrão de 20°. |
| Sentido da Hélice | À direita ou à esquerda. Muda a hélice do vão da coroa e o sentido do vínculo de movimento. |
| Qualidade do loft | Rápida, Padrão, Alta e Ultra usam 5, 7, 9 e 11 seções. Mais seções aumentam o tempo de cálculo. |
| Módulo e relação | O módulo axial é `m`. A relação de redução é `z2 / z1`. Entradas recomendadas para o sem-fim: 1, 2, 4 e 6. A coroa exige pelo menos 17 dentes. |
| Fator de diâmetro | `q = d1 / m` deve ser maior que 2,4. Afeta o diâmetro do sem-fim e o ângulo de avanço. |
| Distância entre centros e deslocamento | `a = 0,5 * m * (q + z2 + 2*x2)`. Informe `x2` para calcular `a`, ou informe um `a` existente para calcular `x2`. Deslocamento positivo pode reduzir o rebaixo e reduz a folga de topo. |
| Comprimento da rosca do sem-fim | O sólido tem exatamente `b1` de comprimento e não tem extensões de eixo. O comprimento roscado útil deve cobrir a corda de engrenamento na garganta da coroa. |
| Largura da face da coroa | A coroa tem largura `b2` e centro maciço. A largura máxima depende do diâmetro externo do sem-fim e do número de entradas. |
| Acabamento | A folga normal é dividida entre sem-fim e coroa. O chanfro das extremidades da coroa é limitado a menos da metade da largura da face. O raio de arredondamento do topo do sem-fim é limitado a `0,35*m`. |

O sem-fim é gerado por varredura de uma ferramenta de seção normal, com construção normal exata para ZN e aproximação equivalente por seção normal para ZA. A coroa é feita em loft a partir de perfis conjugados paralelos do vão do dente e cortada com um padrão circular. A janela mostra as verificações geométricas, o rendimento teórico e uma estimativa de autotravamento. Verifique carga, lubrificação, ajuste e reversibilidade na aplicação real.

## Exemplo

Informe `m = 2 mm`, `z1 = 1`, `z2 = 50`, `q = 18` e uma distância entre centros especificada `a = 70 mm`. O solucionador retorna `x2 = +1,0`, com um aviso de folga para revisar.

## Validação offline

Execute `python -B -m unittest test_math` nesta pasta. Os 53 testes cobrem geometria, limites de entrada, seções do loft, transformações de montagem, sentido da hélice e tratamento da intenção de design. (Escritos para os textos originais em inglês; alguns podem acusar diferenças de texto nesta versão traduzida.)

`worm_math.py` calcula e valida os parâmetros. `worm_builder.py` gera o sem-fim, `gear_builder.py` constrói a coroa, `worm_phase.py` calcula a fase de montagem e `doc_intent.py` escolhe a estratégia de criação para o design atual do Fusion.

## 1.1.0

A versão corrigiu a fase de montagem para sem-fins de uma ou várias entradas, alinhou o bloco estreito da coroa com o limite do loft e refinou o retorno dos parâmetros.

[Licença MIT](LICENSE)
