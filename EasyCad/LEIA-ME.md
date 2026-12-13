# EasyCad (versão em português)

Add-in único do Autodesk Fusion com as ferramentas de CAD da Robotech FTC 26914. Cria um botão **EasyCad** (com a logo da equipe) na aba **Sólido**. Ao clicar, abre uma janela com as ferramentas; escolha uma e ela abre direto. **Somente Windows.**

## Instalar

1. Feche o Fusion.
2. Copie esta pasta **EasyCad** inteira para `%APPDATA%\Autodesk\Autodesk Fusion 360\API\AddIns\` (o resultado deve ser `...\AddIns\EasyCad\EasyCad.py`).
3. Abra o Fusion e um design. **Utilitários → Scripts e Add-Ins** (`Shift+S`) → aba **Add-Ins** → selecione **EasyCad** → **Executar** (marque **Executar na inicialização** para carregar sempre).
4. Na aba **Sólido**, clique em **EasyCad** e escolha a ferramenta.

Não renomeie a pasta nem os arquivos `EasyCad.py` e `EasyCad.manifest`. Instale só uma versão de idioma por vez. Guia completo: https://github.com/robotechftc-dotcom/EasyCad

## Se aparecerem painéis duplicados

Se você instalou antes as ferramentas separadas do FusionKit, pare cada uma em **Add-Ins** e desmarque **Executar na inicialização**. Só o EasyCad deve ficar ativo.

## Teste rápido (primeira instalação)

Este add-in foi montado e simulado fora do Fusion, mas ainda não foi aberto no Fusion de verdade. Confira cada botão:

- [ ] Engrenagem Cilíndrica: gere uma engrenagem de 20 dentes com espessura e furo.
- [ ] Engrenagem Espinha de Peixe: gere uma normal e uma espelhada.
- [ ] Engrenagem Cônica: gere o par padrão (15 e 30 dentes).
- [ ] Engrenagem Sem-fim: gere "Somente Coroa" e depois "Conjunto".
- [ ] Polia Sincronizadora: gere uma polia 5GT com 20 dentes.
- [ ] Treliça de Alívio: selecione uma face plana e gere "Somente Esboço Fechado".

Se algum botão falhar ao carregar, o Fusion mostra um aviso com o motivo e os outros continuam funcionando.

## Trocar a logo

Coloque o arquivo da logo (PNG com fundo transparente) na pasta e rode, com Python 3 e Pillow instalados: `python make_icons.py minha_logo.png`. Depois reinicie o add-in no Fusion.
