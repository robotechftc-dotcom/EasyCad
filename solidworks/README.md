# EasyCad para SolidWorks

🌐 **Português** · [English](README.en.md) · [Español](README.es.md) · [Voltar à página do EasyCad](../README.md)

> ⚠️ **Versão 1.0 experimental.** Ela ainda **não foi testada dentro do SolidWorks**, e o instalador não foi testado no Windows. Os cálculos, os sólidos e os comandos foram testados fora dele, com um simulador. Se você testar, [conte como foi](https://github.com/WinTechLib/EasyCad/issues).

**Você precisa de:** SolidWorks 2019 ou mais novo, de computador (o xDesign, do navegador, não serve), Windows 10 ou 11 e permissão de administrador para instalar.

## Instalar

1. **[⬇️ Baixe o EasyCad-SolidWorks-1.0.zip](https://github.com/WinTechLib/EasyCad/raw/main/downloads/EasyCad-SolidWorks-1.0.zip)**.
2. Feche o SolidWorks.
3. Clique com o botão direito no ZIP → **Extrair tudo**.
4. Na pasta extraída, dê dois cliques em **`instalar.bat`** e aceite o pedido de administrador.
5. Abra o SolidWorks e uma peça nova. A aba **EasyCad** aparece no alto.

Se a aba não aparecer, vá em **Ferramentas → Suplementos** e marque **EasyCad** nas duas colunas.

> O Windows pode avisar "O Windows protegeu o computador", porque o arquivo não tem assinatura digital paga. O código-fonte está nesta pasta, para quem quiser conferir antes. Para continuar, clique em **Mais informações → Executar assim mesmo**.

## Ferramentas

Engrenagem cilíndrica, espinha de peixe, cônica 90°, polia sincronizadora, gerador de correias, correia TPU, treliça de alívio (14 padrões) e distância entre centros. O sem-fim não existe nesta versão.

- **Criar na peça aberta:** selecione antes uma face plana ou um plano e, se quiser, um ponto para o centro. Espinha de peixe, cônica e polia com flanges só nascem em peça nova.
- **Treliça:** selecione a face plana **antes** de clicar no botão.
- **Mudar depois:** para trocar os dentes, crie a peça de novo. A janela lembra os últimos valores.

## Se der errado

[Abra uma issue](https://github.com/WinTechLib/EasyCad/issues) com a mensagem que apareceu, a versão do SolidWorks e o arquivo `easycad.log`. Para achá-lo, digite `%APPDATA%\EasyCad` na barra do Explorador de Arquivos.

## Atualizar ou remover

Para atualizar, feche o SolidWorks e rode o `instalar.bat` da versão nova. Para remover, rode o `desinstalar.bat`.

## Para quem programa

O código é C# (.NET Framework 4.8). Veja [`COMPILAR.txt`](COMPILAR.txt). Não precisa do SolidWorks para compilar. As licenças estão em [`pacote/licencas`](pacote/licencas).
