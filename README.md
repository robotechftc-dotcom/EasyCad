<p align="center"><img src="docs/logo.png" alt="Robotech FTC 26914" width="160"></p>

# EasyCad

🌐 **Português** · [English](README.en.md) · [Español](README.es.md)

Ferramentas de CAD da **Robotech FTC 26914** para o **Autodesk Fusion**, reunidas em um único add-in, em português. Você abre o Fusion, clica no botão **EasyCad** (com a logo da equipe), escolhe a peça, ajusta os números e o Fusion cria o sólido pronto.

Baseado no [FusionKit](https://github.com/000ZJM000/FusionKit) (MIT), de Jeremy. Interface traduzida e várias funções novas para a nossa rotina de robótica.

> Somente **Windows**. Feito para o Fusion pessoal, educacional ou comercial.

## Ferramentas

| Ferramenta | O que cria |
| --- | --- |
| Engrenagem Cilíndrica | Engrenagem reta evolvente em sólido, com espessura e furo |
| Engrenagem Espinha de Peixe | Engrenagem em V (duas hélices opostas), com opção **espelhada** para formar par |
| Engrenagem Cônica (90°) | Par pinhão + coroa, eixos a 90°, com furo separado em cada uma |
| Engrenagem Sem-fim | Sem-fim e coroa, separados ou em conjunto |
| Polia Sincronizadora | Polia dentada em sólido (GT, HTD e **XL**), com furo e flange opcional |
| Treliça de Alívio | Recortes de alívio de peso em faces planas |

Todas as janelas mostram os **raios e diâmetros** (primitivo, externo, raiz, furo) enquanto você digita, para saber se a peça serve antes de criá-la.

## Baixar

Escolha o idioma da interface do add-in e baixe o ZIP (ficam na pasta [`downloads/`](downloads)):

| Idioma | Arquivo |
| --- | --- |
| **Português (Brasil)** | [`downloads/EasyCad-pt-BR.zip`](downloads/EasyCad-pt-BR.zip) |
| English | [`downloads/EasyCad-en.zip`](downloads/EasyCad-en.zip) |
| Español | [`downloads/EasyCad-es.zip`](downloads/EasyCad-es.zip) |

Cada ZIP contém uma pasta chamada **`EasyCad`**. É essa pasta que você instala. As três versões são o mesmo add-in em idiomas diferentes, então instale **apenas uma**. As pastas com o código são `EasyCad/` (português), `languages/en/EasyCad/` e `languages/es/EasyCad/`.

> Se o repositório for privado, só quem foi convidado consegue baixar. Para compartilhar os ZIPs com todos, deixe o repositório público ou publique-os em **Releases**.

## Instalar

1. Feche o Fusion.
2. Copie a pasta **`EasyCad`** inteira para:

   ```
   %APPDATA%\Autodesk\Autodesk Fusion 360\API\AddIns\
   ```

   (cole esse caminho na barra do Explorador de Arquivos). O resultado deve ser `...\AddIns\EasyCad\EasyCad.py`.
3. Abra o Fusion e um design. Vá em **Utilitários → Scripts e Add-Ins** (`Shift+S`) → aba **Add-Ins**.
4. Selecione **EasyCad** e clique em **Executar**. Marque **Executar na inicialização** para carregar sempre.
5. Na aba **Sólido** aparece o botão **EasyCad**. Clique, escolha a ferramenta e **Abrir**.

Não renomeie a pasta nem os arquivos `EasyCad.py` e `EasyCad.manifest`.

### Atualizar, trocar de idioma ou remover

- **Atualizar / trocar de idioma:** no Fusion, selecione **EasyCad** em Add-Ins e clique em **Parar**. Feche o Fusion, substitua a pasta `EasyCad` pela nova e abra de novo.
- **Remover:** pare o add-in, desmarque **Executar na inicialização** e apague a pasta `EasyCad`.
- **Painéis duplicados:** se você usou antes as ferramentas separadas do FusionKit, pare cada uma em Add-Ins e desmarque **Executar na inicialização**. Só o EasyCad deve ficar ativo.

## Como usar

Todas as peças são criadas **na origem, no plano XY**. Depois, use **Mover** no Fusion para posicionar. Todos os valores de comprimento estão em **mm**.

Veja o guia completo, campo por campo, em [`docs/guia-de-uso.md`](docs/guia-de-uso.md). Resumo:

- **Engrenagem Cilíndrica:** informe módulo, dentes, ângulo de pressão, **Espessura** e **Furo Central** (sem furo, redondo com diâmetro livre, hexagonal 5 mm ou 7 mm). Clique em OK.
- **Espinha de Peixe:** mesmos campos, mais **Ângulo da Hélice** e **Espelhada**. Para um par, crie uma normal e outra espelhada com os mesmos dados.
- **Engrenagem Cônica:** módulo, dentes do pinhão e da coroa, largura da face (menor que a distância do cone) e **um furo para cada engrenagem**.
- **Polia Sincronizadora:** escolha família (GT, HTD ou XL), tamanho e dentes; defina **Espessura**, furo e, se quiser, **Com borda (flange)**.
- **Sem-fim:** guia em `EasyCad/tools/worm/README.md`. **Treliça:** selecione uma face plana e siga a janela.

### Furo hexagonal

Hexágono com a medida de **5 mm ou 7 mm entre faces**, com a ponta para cima e um círculo de Ø0,8 mm em cada um dos 6 vértices (alívio de canto).

## Observações importantes

- As medidas do perfil **XL** são nominais de referência. Confira com o desenho do fabricante da sua correia antes de produzir.
- A espinha de peixe é feita por varredura com torção e espelho no plano do meio. Se a hélice sair com a mão trocada, use **Espelhada**.
- Confira sempre as peças no Fusion antes de imprimir ou usinar.

## Problemas e sugestões

Abra uma [issue](../../issues) com: nome da ferramenta, versão do Fusion, passos para reproduzir e o texto do erro (print da mensagem). Veja também o [histórico de versões](CHANGELOG.md).

## Licença e créditos

MIT. Veja [`LICENSE`](LICENSE) e a pasta `EasyCad/licenses`.

- Base: [FusionKit](https://github.com/000ZJM000/FusionKit), de Jeremy (MIT).
- Gerador de engrenagem cônica: crédito a R. Marchese.
- Treliça de Alívio: inclui pyclipper (MIT) e Clipper (Boost Software License).
- Tradução, integração EasyCad e novas funções: Robotech FTC 26914.
