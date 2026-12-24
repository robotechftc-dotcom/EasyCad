<p align="center"><img src="docs/logo.png" alt="Robotech FTC 26914" width="160"></p>

# EasyCad

🌐 **Português** · [English](README.en.md) · [Español](README.es.md)

Ferramentas de CAD da **Robotech FTC 26914** para o **Autodesk Fusion**, reunidas em um único add-in, em português. Você abre o Fusion, clica no botão **EasyCad** (com a logo da equipe), escolhe a peça, ajusta os números e o Fusion cria o sólido pronto.

Baseado no [FusionKit](https://github.com/000ZJM000/FusionKit) (MIT), de Jeremy. Interface traduzida e várias funções novas para a nossa rotina de robótica.

> Somente **Windows**. Feito para o Fusion pessoal, educacional ou comercial.

## Ferramentas

Serve para equipes de **FTC** e **FRC**. A janela do EasyCad abre no canto direito, com uma imagem para cada ferramenta: clique na imagem para abrir.

### Engrenagens

| Cilíndrica | Espinha de Peixe | Cônica (90°) | Sem-fim |
| :---: | :---: | :---: | :---: |
| <img src="EasyCad/resources/previews/spur.png" width="110" alt="Cilíndrica"> | <img src="EasyCad/resources/previews/herringbone.png" width="110" alt="Espinha de Peixe"> | <img src="EasyCad/resources/previews/bevel.png" width="110" alt="Cônica (90°)"> | <img src="EasyCad/resources/previews/worm.png" width="110" alt="Sem-fim"> |

| Ferramenta | O que cria |
| --- | --- |
| Engrenagem Cilíndrica | Engrenagem reta evolvente em sólido, com espessura e furo |
| Engrenagem Espinha de Peixe | Engrenagem em V (duas hélices opostas), com opção **espelhada** para formar par |
| Engrenagem Cônica (90°) | Par pinhão + coroa, eixos a 90°, com furo separado em cada uma |
| Engrenagem Sem-fim | Sem-fim e coroa, separados ou em conjunto |

### Polias e correias

| Polia | Gerador de correias | Correia TPU |
| :---: | :---: | :---: |
| <img src="EasyCad/resources/previews/pulley.png" width="110" alt="Polia"> | <img src="EasyCad/resources/previews/belt.png" width="110" alt="Gerador de correias"> | <img src="EasyCad/resources/previews/belt_tpu.png" width="110" alt="Correia TPU"> |

| Ferramenta | O que cria |
| --- | --- |
| Polia Sincronizadora | Polia dentada em sólido (GT, HTD e XL), com furo e flange opcional |
| Gerador de correias | Correia 3D no formato real de trabalho, em volta de duas polias (GT2, HTD e XL) |
| Correia personalizada (TPU) | Correia redonda em sólido, para imprimir em TPU |

### Alívio e calculadora

| Treliça de Alívio | Distância entre centros |
| :---: | :---: |
| <img src="EasyCad/resources/previews/lattice.png" width="110" alt="Treliça de Alívio"> | <img src="EasyCad/resources/previews/calc.png" width="110" alt="Distância entre centros"> |

| Ferramenta | O que faz |
| --- | --- |
| Treliça de Alívio | Recortes de alívio de peso em faces planas |
| Distância entre centros | Calcula a distância entre eixos para engrenagem, polia e correia ou corrente (REV e goBILDA). Não cria peça |

Cada peça gerada vira um **componente** próprio e um **grupo no histórico** com o mesmo nome. A Treliça de Alívio altera a peça existente e só agrupa o que fez.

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
5. Na aba **Sólido** aparece o botão **EasyCad**. Clique, clique na imagem da ferramenta.

Não renomeie a pasta nem os arquivos `EasyCad.py` e `EasyCad.manifest`.

### Atualizar, trocar de idioma ou remover

- **Atualizar / trocar de idioma:** no Fusion, selecione **EasyCad** em Add-Ins e clique em **Parar**. Feche o Fusion, substitua a pasta `EasyCad` pela nova e abra de novo.
- **Remover:** pare o add-in, desmarque **Executar na inicialização** e apague a pasta `EasyCad`.
- **Painéis duplicados:** se você usou antes as ferramentas separadas do FusionKit, pare cada uma em Add-Ins e desmarque **Executar na inicialização**. Só o EasyCad deve ficar ativo.

## Como usar

As peças são criadas **na origem, no plano XY**. Depois use **Mover** no Fusion para posicionar. Todos os comprimentos estão em **mm**.

O guia completo, campo por campo, está em [`docs/guia-de-uso.md`](docs/guia-de-uso.md).

### Furos disponíveis

| Furo | Medida |
| --- | --- |
| Sem furo / Redondo | Diâmetro livre |
| Hexagonal 5 mm e 7 mm | Entre faces, com alívio de Ø0,8 mm nos 6 cantos |
| Hexagonal 3/8" e 1/2" | Entre faces, com o mesmo alívio nos cantos |
| REX 8 mm (goBILDA) | Sextavado de 7 mm entre faces com os cantos num círculo de 8 mm |
| Hub goBILDA | Centro de 14 mm e 4 furos de 4,15 mm num quadrado de 16 mm |

O campo **Folga do Furo** aceita de **-2 a +2 mm**: positivo deixa o encaixe solto, negativo aperta. Vale na cilíndrica, espinha de peixe, cônica e polia.

## Observações importantes

- Os dentes das correias usam medidas nominais. O encaixe da HTD na polia não foi simulado: imprima um trecho de teste antes de depender dela.
- As medidas do perfil **XL** são nominais de referência. Confira com o desenho do fabricante da sua correia antes de produzir.
- A espinha de peixe é feita por varredura com torção e espelho no plano do meio. Se a hélice sair com a mão trocada, use **Espelhada**.
- Confira sempre as peças no Fusion antes de imprimir ou usinar.

## Problemas e sugestões

Abra uma [issue](../../issues) com: nome da ferramenta, versão do Fusion, passos para reproduzir e o texto do erro (print da mensagem). Veja também o [histórico de versões](CHANGELOG.md).

## Licença, créditos e condições de uso

O código é licenciado sob **MIT** (veja [`LICENSE`](LICENSE) e a pasta [`EasyCad/licenses`](EasyCad/licenses)). Cada componente de terceiros mantém a sua própria licença.

### Créditos

| Componente | Origem | Licença |
| --- | --- | --- |
| Base do add-in (engrenagens cilíndrica e cônica, sem-fim, polia, treliça) | [FusionKit](https://github.com/000ZJM000/FusionKit), de Jeremy | MIT |
| Gerador de engrenagem cônica | Crédito a R. Marchese (indicado no FusionKit original) | conforme o FusionKit |
| Treliça de Alívio: biblioteca pyclipper 1.4.0 | Ratajc, Treyer, Chalton | MIT |
| Treliça de Alívio: biblioteca Clipper 6.4.2 (dentro do pyclipper) | Angus Johnson | Boost Software License 1.0 |
| Tradução, integração EasyCad, furo hexagonal, espinha de peixe, flange, polia XL, furos novos e folga, correias, calculadora e janela nova | Robotech FTC 26914 | MIT |

Os textos completos estão em `EasyCad/licenses/` e em `EasyCad/tools/lattice/_vendor/THIRD_PARTY_NOTICES.txt`.

### Condições de uso

Pedimos a quem usar, copiar ou adaptar o EasyCad:

1. **Mantenha os créditos e a licença.** Ao redistribuir, inclua o `LICENSE`, a pasta `licenses/` e os avisos de direitos autorais, como a licença MIT exige.
2. **Cite a fonte.** Se publicar uma versão sua, diga que ela é baseada no EasyCad da Robotech FTC 26914 e no FusionKit, e com link para este repositório.
3. **Indique o que mudou.** Descreva as alterações no seu `CHANGELOG`, para ninguém confundir a sua versão com a original.
4. **Use outro nome e outra logo em versões modificadas.** O nome "EasyCad" e a logo da Robotech FTC 26914 identificam a versão original da equipe.
5. **Sem garantia.** O add-in é oferecido "como está". Confira sempre as peças no Fusion antes de imprimir ou usinar.

Para parcerias, dúvidas ou pedidos de autorização, abra uma [issue](../../issues) neste repositório.
