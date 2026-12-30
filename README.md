# Giro de Rua

Protótipo de direção em português brasileiro. São seis carros para escolher em duas faixas, cada um com a sua mecânica. Há dois mapas fictícios, escolhidos na pausa ou na oficina, cada um com o seu recorde:

- **Vila Nova** (São Paulo), 798 m: comércio de bairro, viaduto, um trecho de terra e duas lombadas.
- **Ladeira do Farol** (Pernambuco), 746 m: sítio histórico à beira-mar, casario colorido, paralelepípedo e ladeiras fortes.

![Largada na Vila Nova](docs/largada.png)

![Ladeira do Farol](docs/farol.png)

![Os seis carros](docs/frota.png)

[Escolha do carro](docs/carros.png)

[Visão de quem dirige](docs/cabine.png) · [Oficina](docs/oficina.png) · [Classificados](docs/usados.png)

## Carros

| Carro | Ano | Comprimento × largura × altura (mm) | Entre-eixos (mm) | Papel |
| --- | --- | --- | --- | --- |
| VW Gol 1.6 Mi | 2000 | 3883 × 1621 × 1415 | 2468 | Para começar |
| VW Gol 1.0 16V Turbo | 2001 | 3883 × 1621 × 1415 | 2468 | Jogador, nos classificados |
| Chevrolet Chevette SL | 1976 | 4120 × 1570 × 1320 | 2395 | Rival |
| Fiat 147 Spazio TR | 1983 | 3742 × 1545 × 1350 | 2225 | Rival |
| Fiat Uno Mille | 1991 | 3692 × 1548 × 1445 | 2361 | Para começar |
| Chevrolet Kadett SL/E | 1989 | 3998 × 1663 × 1390 | 2520 | Rival |
| VW Fusca 1300 | 1969 | 4026 × 1540 × 1500 | 2400 | Para começar |
| Fiat Palio Fire | 2008 | 3827 × 1634 × 1433 | 2373 | Intermediário |
| VW Golf GTI | 2004 | 4149 × 1735 × 1439 | 2511 | Intermediário |
| Toyota Hilux SRV 3.0 | 2012 | 5260 × 1835 × 1860 | 3085 | Intermediário |

Os dois rivais são sorteados a cada corrida, com cores de época. As medidas do Gol, do Spazio, do Palio, do Golf e da Hilux e as externas do Chevette vêm de fichas publicadas. Falta conferir em catálogo de época o entre-eixos do Chevette, as medidas do Uno e do Fusca, as do Kadett (as fontes divergem) e os detalhes de acabamento de cada versão. Os rivais saem da mesma faixa do carro escolhido.

Cada carro tem uma ficha em `mecanica/fichas/`. Potência, torque e massa seguem fichas publicadas quando existem. Relações de marcha, diferencial e distribuição de peso são estimativas. Cada carro guarda o próprio desgaste e o dinheiro é um só. Troque de carro na pausa ou na oficina. A faixa dos modernos fica para outra versão.

## Desenvolvimento

Use Godot 4.7.1 ou mais nova da série 4.7, Jolt, renderizador de compatibilidade e física a 120 Hz. Na raiz do projeto:

```sh
godot --headless --import
godot --headless --script testes/mecanica.gd
godot --headless --fixed-fps 120 --script testes/pista.gd
bash testes/rodar.sh
godot
```

W acelera, S freia, A/D esterçam, C pisa na embreagem e espaço aciona o freio de mão. O teste de pista acelera sem esterçar para conferir o dano na primeira curva. O teste de arrancada usa a embreagem pelo botão de volume.

## Estrutura

- `mecanica/` contém o estado serializável, os parâmetros do carro, o balanço de torque, a térmica e a economia. Não depende de nós de cena.
- `mecanica/fichas/` tem uma ficha JSON por carro.
- `mundo/chassi.gd` liga a unidade de força ao controlador de rodas, suspensão e diferenciais. As zonas recebem o impulso do contato no referencial do carro.
- `mundo/mapas.gd` descreve os mapas: traçado, morros, lombadas, poças, piso e cenário. `bairro.gd` monta a Vila Nova e `farol.gd`, a Ladeira do Farol, com as texturas de `ferramentas/farol.py`.
- `mundo/perseguicao.gd` é a câmera de perseguição, `fumaca.gd` as nuvens e `rastros.gd` as marcas e faíscas.
- `mundo/` gera geometria e agrupa superfícies por trecho. Os PNGs são distribuídos prontos. Os geradores opcionais em `ferramentas/` usam Python, Pillow, NumPy e SciPy.
- `mundo/frota.gd` lista os carros, as medidas e as cores. `mundo/modelo.gd` monta a carroceria sobre a física. Cada carro tem uma superfície opaca (`carro.gdshader`), uma de vidro com frestas e letreiros (`carro_vidro.gdshader`), uma malha simples só para a sombra, uma roda repetida quatro vezes e uma folha de desenhos de 1024 × 1024.
- `ferramentas/carros/` transforma os modelos originais nos GLB do jogo: acerta as medidas, separa as peças, reduz a malha e, no Gol, modela a traseira de duas portas. `leve.py` tira o que nunca aparece, grava a luz ambiente nos vértices e junta tudo em poucas superfícies. Os arquivos `det_*.py` guardam o que é próprio de cada carro. `rodas3.py` modela pneus, rodas e calotas do trio. `gol3.py` e `uno3.py` refazem as partes da lataria que os modelos de origem traziam erradas. `golf4.py` refaz o Golf de quatro portas brasileiro a partir de um de duas, com as linhas medidas em foto. `assa.py` fotografa o miolo das lanternas e dos faróis do modelo original para desenhar na lente. Gol, Fusca, Uno, Palio, Golf e Hilux são a referência de acabamento. Chevette, 147 e Kadett ainda estão no acabamento anterior. `ferramentas/retratos.gd` e `ferramentas/fotos.gd` refazem as imagens da interface e da documentação.

## Créditos

[Godot Easy Vehicle Physics](https://github.com/DAShoe1/Godot-Easy-Vehicle-Physics) de David Shoemaker e colaboradores, revisão c392257f54f6ca537dc10bc5badad0c060f18982. Scripts de veículo e roda sob [MIT](addons/gevp/LICENSE). A adaptação local usa a configuração de ABS de cada eixo e isola o torque do freio de mão nas rodas traseiras. Motor [Godot](https://godotengine.org/license/).

Modelos de carro publicados no Sketchfab com a licença [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), todos modificados:

- [Saveiro G3](https://sketchfab.com/3d-models/2b5c1ffec3b545168ab5280296cd5ffa), de Ramon.Dos.Santos. Base da frente e do interior do Gol. A traseira foi modelada para este jogo.
- [Chevrolet Chevette SL 76](https://sketchfab.com/3d-models/2322139894c545b6838000f08d853662), de Laerte.Hubaleque.
- [Fiat 147 Spazio TR](https://sketchfab.com/3d-models/5d32df1aa9c24aa8950d7df93ea97e55), de Tomas Rubianes (rasamot).
- [Fiat Uno 2001](https://sketchfab.com/3d-models/cf685e42e7b54f348f6d5c145f1175dc), de B.M.A.
- [Opel Kadett E](https://sketchfab.com/3d-models/ebfcbe8a80464f2aa65fb19c90070647), de poormancantaffordto3dmodels.
- [Beetle/Fusca](https://sketchfab.com/3d-models/cb6e82e73386448fb3b4e2dd25255a5e), de soujagah.
- [Palio Fire 2008](https://sketchfab.com/3d-models/7ee1eddd37e54b1fb038a6e7ced29d4d), de Davi Melo.
- [Golf R32](https://sketchfab.com/3d-models/8171332b39be45e896a7fdf3c3e66354), de Nick Broad. As laterais de quatro portas e os para-choques do GTI foram modelados para este jogo.
- [Toyota Hilux 2007](https://sketchfab.com/3d-models/0234ebed01ee4b87affed0e58673247e), de David_Holiday.

Céu e texturas da [Poly Haven](https://polyhaven.com), em CC0: wide_street_01, asphalt_02, painted_plaster_wall, painted_metal_shutter, concrete_wall_008, clay_roof_tiles_02, brick_wall_006 e bark_brown_02. Nomes e emblemas pertencem às montadoras. O projeto não tem vínculo com elas.

## Como correr

Acelere para largar contra dois rivais. São duas voltas. As marcas laranja no mapa indicam lombadas. Faça a primeira passagem abaixo de 25 km/h. A chave de boca abre a oficina. Use a pausa para recolocar o carro na rua com três segundos de penalidade. O prêmio é creditado uma vez ao completar a prova.

- Na primeira vez, escolha o nível. Dá para mudar na pausa.
  - **Automático**: acelere, freie e esterce. O jogo troca as marchas, cuida da embreagem e liga o ABS. Toque em **RÉ** com o carro parado para dar ré.
  - **Manual fácil**: arraste a alavanca pelo H. A embreagem é automática, a redução que estouraria o motor é recusada e o motor não morre. Freios com ABS.
  - **Manual completo**: segure um botão de volume para pisar na embreagem. Ao soltar, a embreagem volta sozinha: rápido até o ponto, devagar na faixa de acoplamento e mais depressa com o giro alto. Se o motor ameaçar morrer, ela segura no ponto. Na pausa, troque para **Embreagem na tela** se preferir o pedal deslizante. O ABS só existe se o carro tiver.
- A alavanca só troca por arrasto. Encoste em qualquer lugar do câmbio e arraste: a manopla anda pelos trilhos do H e precisa passar pelo neutro para mudar de coluna. Um toque sem arrasto não engata. Sem embreagem no manual completo, a marcha arranha e a alavanca volta. O anel azul sugere a próxima marcha e o conta-giros pisca na hora de subir.
- Os botões de volume só viram embreagem no manual completo, durante a corrida. Nos outros casos ajustam o volume do jogo, que também tem os botões − e + na pausa.
- A tela mostra só o que o nível usa. O freio de mão aparece com o carro parado e, com assistência, solta sozinho ao acelerar engatado. **Partida** só aparece com o motor desligado.
- Em paisagem, segure o telefone como volante: 40° de inclinação esterçam tudo no Gol 1.6 e 36° no Turbo, com resposta suave perto do centro. Ajuste o centro na pausa. Se preferir setas, desligue a inclinação na pausa. As setas entram em rampa para um toque curto não jogar o volante no batente. O controle combina gravidade, acelerômetro e giroscópio. A vibração por pulsos depende do aparelho.
- Na ladeira, puxe o freio de mão, encontre o ponto e dê torque antes de soltá-lo. Se o motor morrer, desacople a transmissão e toque em **Partida**.
- Teclado adicional: M passa para o próximo nível, 1–5, N e R selecionam marchas, I dá partida, V troca câmera, O abre a oficina, P pausa e Backspace recoloca o carro. Espaço alterna o freio de mão.
- Os reparos, o odômetro, os fluidos, o recorde, as preferências e o saldo ficam em `user://garagem.json`. A gambiarra aguenta menos esforço. A durabilidade da peça de desmanche é sorteada. Peças reforçadas têm uma reserva maior de resistência.

## Na oficina e nos classificados

Depois da corrida, percorra os sintomas com as setas. Toque em **Ouvir barulho novamente** para associar o som à peça. Cada preço autoriza o serviço daquela peça. A oficina pode sugerir outra troca depois do reparo. Compare a sugestão com o diagnóstico. Se o saldo não cobrir o conserto mais barato, pode pedir um adiantamento. No máximo metade de cada prêmio é retida até a quitação.

O botão **Usados** abre uma oferta por vez. Você tem 60 segundos para ligar, acelerar e conferir a lataria antes de pechinchar. Há duas versões do Gol. O 1.0 Turbo tem mais potência em alta, atraso de enchimento, ABS, menos vão livre e outra relação de direção. O negócio inclui entregar o carro atual. A segunda confirmação paga a diferença, troca o carro e reinicia a corrida. A inspeção não remove defeitos. A próxima oferta muda após terminar a corrida ou fechar a troca.

Para praticar, abra a pausa antes da largada e selecione **Treinar na ladeira**. Esse treino usa o carro da garagem e não paga prêmio. Com a embreagem na tela e os dois polegares ocupados, deslize da embreagem para a direita para soltar o freio de mão. Se o cabo romper, os níveis assistidos ficam indisponíveis até o reparo e o engate exige acertar a rotação.

## Testes e exportação

Execute `bash testes/rodar.sh` no Linux. Com tela e áudio, execute também `godot --script testes/interface.gd` para exercitar a reprodução dos sons. Acrescente `-- --foto` para gravar capturas no diretório de dados do jogo.

Para Android, instale os modelos de exportação da mesma versão da Godot, configure o JDK e o SDK Android no editor e rode `mkdir -p build && godot --headless --export-release Android build/Giro.apk`. O preset ARM64 gera um pacote sem assinatura. Assine com o apksigner e valide com `apksigner verify` antes de instalar. Mantenha chaves de assinatura fora do repositório.

A fonte Barlow Condensed usa [SIL OFL](interface/OFL.txt). Os WAVs são sintéticos. Os scripts de geração são opcionais. O jogo não usa serviços externos.

As falas de cada mapa foram geradas fora do aparelho por `ferramentas/vozes.py`, com vozes neurais prontas e sem clonar ninguém: [Piper](https://huggingface.co/rhasspy/piper-voices) pt_BR `faber`, `cadu` e `jeff` (dados CC0; `faber` parte de um modelo base treinado no Hi-Fi TTS), `edresson` ([TTS-Portuguese Corpus](https://github.com/Edresson/TTS-Portuguese-Corpus), CC BY 4.0) e a voz `pf_dora` do [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) (Apache 2.0). O sotaque do Recife vem de regras sobre os fonemas. A conferência usou o [faster-whisper](https://huggingface.co/Systran/faster-whisper-small).

## Validação em aparelho

Antes de considerar a meta de desempenho cumprida, medir o tempo de quadro no Android em modo de produção, com três veículos na ladeira, fumaça ligada e áudio ativo. Registrar modelo, GPU, resolução e percentis de tempo por quadro após aquecimento. A 60 FPS o orçamento é de 16,67 ms por quadro. Conferir o sentido da inclinação com o telefone em paisagem, o comportamento da vibração no ponto e o retorno do jogo depois de bloquear a tela.

A física é uma aproximação destinada ao jogo. O circuito e os parâmetros mecânicos são fictícios. Os tempos térmicos e de desgaste foram comprimidos. As falhas e os reparos não servem como instruções de manutenção ou direção de um veículo real.

[Resultados dos ensaios e limites desta versão](docs/validacao.md)
