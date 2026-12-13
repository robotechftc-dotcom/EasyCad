# EasyCad

Add-in único do Autodesk Fusion com as ferramentas de CAD da Robotech FTC 26914. Cria um botão **EasyCad** (com a logo da equipe) na aba **Sólido**. Ao clicar, abre uma janela com as ferramentas; escolha uma e ela abre direto:

| Botão | O que faz |
| --- | --- |
| Engrenagem Cilíndrica | Perfil de engrenagem evolvente no esboço ativo |
| Engrenagem Cônica (90°) | Par de engrenagens cônicas retas |
| Engrenagem Sem-fim | Sem-fim e coroa (GB/T 10085), separados ou em conjunto com juntas |
| Polia Sincronizadora | Esboço de polia GT (2GT/3GT/5GT) ou HTD |
| Treliça de Alívio | Recortes de alívio de peso em faces planas |

Somente Windows (a Treliça de Alívio usa uma biblioteca para Windows x64).

## Instalar

1. Feche o Fusion.
2. Copie a pasta **EasyCad** inteira para:
   `%APPDATA%\Autodesk\Autodesk Fusion 360\API\AddIns\`
   (cole esse caminho na barra do Explorador de Arquivos).
   A pasta final deve ficar `...\AddIns\EasyCad\EasyCad.py`.
3. Abra o Fusion e um design. Vá em **Utilitários → Scripts e Add-Ins** (`Shift+S`) → aba **Add-Ins**, selecione **EasyCad** e clique em **Executar**. Marque **Executar na inicialização** para ele carregar sempre.
4. Na aba **Sólido** aparece o botão **EasyCad**, com a logo. Clique nele e escolha a ferramenta.

Não renomeie a pasta nem os arquivos `EasyCad.py` e `EasyCad.manifest`.

## Se aparecerem painéis duplicados

Se você instalou antes as ferramentas separadas (Lightening Lattice, Gerador de Engrenagem Sem-fim, Gerador de Polia Sincronizadora), elas continuam ativas e criam painéis e botões próprios. Em **Utilitários → Scripts e Add-Ins → Add-Ins**, selecione cada uma, clique em **Parar** e desmarque **Executar na inicialização**. Depois reinicie o Fusion. Só o **EasyCad** deve ficar ativo.

Se o botão do EasyCad aparecer só dentro do painel (sem o ícone grande), clique com o botão direito nele e escolha a opção de fixar na barra de ferramentas (uma vez só).

## Teste rápido (faça uma vez, na primeira instalação)

Este add-in foi montado e simulado fora do Fusion, mas ainda não foi aberto no Fusion de verdade. Confira cada botão:

- [ ] Engrenagem Cilíndrica: crie um esboço, abra o botão, gere uma engrenagem de 20 dentes.
- [ ] Engrenagem Cônica: gere o par padrão (15 e 30 dentes).
- [ ] Engrenagem Sem-fim: gere "Somente Coroa" e depois "Conjunto".
- [ ] Polia Sincronizadora: gere uma polia 5GT com 20 dentes.
- [ ] Treliça de Alívio: selecione uma face plana e gere "Somente Esboço Fechado".

Se algum botão falhar ao carregar, o Fusion mostra um aviso com o motivo e os outros continuam funcionando. Mande o texto do aviso para corrigirmos.

## Trocar a logo

Coloque o arquivo da logo (PNG com fundo transparente) na pasta e rode, com Python 3 e Pillow instalados:

    python make_icons.py minha_logo.png

Isso regera os ícones em `resources/`. Reinicie o add-in no Fusion para ver a mudança.

## Estrutura

    EasyCad/
      EasyCad.py / .manifest   ponto de entrada (cria o painel e carrega as ferramentas)
      resources/                     ícones do menu (logo)
      tools/spur, bevel, worm, pulley, lattice
      licenses/                      licenças e créditos

## Créditos e licença

Baseado no FusionKit, de Jeremy (MIT), com interface em português. O gerador de engrenagem cônica credita R. Marchese. A Treliça de Alívio inclui pyclipper (MIT) e Clipper (Boost Software License). Veja a pasta `licenses`.

## Novidades: altura, furos, flange e correia XL

- **Engrenagem Cilíndrica**: campo *Espessura* e *Furo Central* (Sem furo / Redondo com diâmetro livre / Hexagonal 5 mm / Hexagonal 7 mm). O hexagonal tem a medida entre faces (5 ou 7 mm), ponta para cima, com círculos de Ø0,8 mm em cada um dos 6 vértices.
- **Polia Sincronizadora**: agora cria o **sólido** (não só o esboço), com *Espessura*, os mesmos furos, a opção *Com borda (flange) nos dois lados* e a nova família **XL** (passo 5,08 mm).
  - Espessura = largura da parte dentada. Cada flange tem 1,5 mm de espessura, Ø externo + 4 mm, com chanfro interno de 1,3 mm, e é acrescentado por fora dessa espessura.
  - As medidas do perfil XL são nominais de referência; confira com o desenho do seu fabricante.

## Raios na tela de configuração

As janelas da Engrenagem Cilíndrica, Engrenagem Cônica e Polia mostram os raios (e diâmetros) em mm, atualizando na hora enquanto você muda os campos, antes de criar a peça: primitivo, externo, raiz, furo e flange (quando houver).


- **Engrenagem Cônica**: agora tem *Furo do Pinhão* e *Furo da Coroa*, escolhidos separadamente (Sem furo / Redondo com diâmetro livre / Hexagonal 5 mm / Hexagonal 7 mm). A janela avisa se o furo é grande demais para a engrenagem.

## Espinha de peixe e posicionamento

- Nova ferramenta **Engrenagem Espinha de Peixe**: duas hélices opostas (em V) pelo ângulo β (varredura com torção + espelho no meio; cria só 2 ou 3 esboços e 1 plano, todos ocultos), com *Espessura*, furo e a opção **Espelhada (mão oposta)**. Para um par engrenar, crie uma normal e outra espelhada, com os mesmos dados.
- Foram retiradas as opções *Ponto Central* e *Plano ou Face* da Engrenagem Cilíndrica, Cônica e Polia: as peças são criadas na origem, no plano XY. Depois use *Mover* no Fusion para posicionar.
