# Giro de Rua

Protótipo de direção em português brasileiro. O Atlas 1.6 Mi tem tração dianteira, câmbio de cinco marchas, massa de 985 kg e não tem ABS. Os parâmetros são estimativas de projeto. A pista fictícia de Vila Nova tem 798 m.

![Largada na Vila Nova](docs/largada.png)

[Oficina](docs/oficina.png) · [Classificados](docs/usados.png)

## Desenvolvimento

Use Godot 4.7.2, Jolt, renderizador de compatibilidade e física a 120 Hz. Na raiz do projeto:

```sh
godot --headless --import
godot --headless --script testes/mecanica.gd
godot --headless --fixed-fps 120 --script testes/pista.gd
godot
```

W acelera, S freia, A/D esterçam, C pisa na embreagem e espaço aciona o freio de mão. O teste de pista acelera sem esterçar para conferir o dano na primeira curva.

## Estrutura

- `mecanica/` contém o estado serializável, os parâmetros do carro, o balanço de torque, a térmica e a economia. Não depende de nós de cena.
- `mundo/chassi.gd` liga a unidade de força ao controlador de rodas, suspensão e diferenciais. As zonas recebem o impulso do contato no referencial do carro.
- `mundo/` gera geometria e agrupa superfícies por trecho. Os PNGs são distribuídos prontos. Os geradores opcionais em `ferramentas/` usam Python, Pillow, NumPy e SciPy.

## Créditos

[Godot Easy Vehicle Physics](https://github.com/DAShoe1/Godot-Easy-Vehicle-Physics) de David Shoemaker e colaboradores, revisão c392257f54f6ca537dc10bc5badad0c060f18982. Scripts de veículo e roda sob [MIT](addons/gevp/LICENSE). A adaptação local usa a configuração de ABS de cada eixo e isola o torque do freio de mão nas rodas traseiras. Motor [Godot](https://godotengine.org/license/).

## Como correr

Acelere para largar contra dois rivais. São duas voltas. As marcas laranja no mapa indicam lombadas. Faça a primeira passagem abaixo de 25 km/h. A chave de boca abre a oficina. Use a pausa para recolocar o carro na rua com três segundos de penalidade. O prêmio é creditado uma vez ao completar a prova.

- O padrão assistido cuida da embreagem e das trocas. Toque em **Assistido** para mudar para manual. Em ponto morto, pise na embreagem até em cima, selecione a primeira e solte devagar enquanto acelera. No H, toque na posição ou arraste até ela. O meio é neutro.
- Em paisagem, segure o telefone como volante. Ajuste o centro na pausa. Use as setas se preferir. O controle combina gravidade, acelerômetro e giroscópio. A vibração por pulsos depende do aparelho.
- Na ladeira, puxe o freio de mão, encontre o ponto e dê torque antes de soltá-lo. Se o motor morrer, desacople a transmissão e toque em **Partida**.
- Teclado adicional: M alterna assistência, 1–5, N e R selecionam marchas, I dá partida, V troca câmera, O abre a oficina, P pausa e Backspace recoloca o carro. Espaço alterna o freio de mão.
- Os reparos, o odômetro, os fluidos, o recorde, as preferências e o saldo ficam em `user://garagem.json`. A gambiarra aguenta menos esforço. A durabilidade da peça de desmanche é sorteada. Peças reforçadas têm uma reserva maior de resistência.

## Na oficina e nos classificados

Depois da corrida, percorra os sintomas com as setas. Toque em **Ouvir barulho novamente** para associar o som à peça. Cada preço autoriza o serviço daquela peça. A oficina pode sugerir outra troca depois do reparo. Compare a sugestão com o diagnóstico. Se o saldo não cobrir o conserto mais barato, pode pedir um adiantamento. No máximo metade de cada prêmio é retida até a quitação.

O botão **Usados** abre uma oferta por vez. Você tem 60 segundos para ligar, acelerar e conferir a lataria antes de pechinchar. Há duas versões do hatch. O 1.0 Turbo tem mais potência em alta, atraso de enchimento, ABS, menos vão livre e outra relação de direção. O negócio inclui entregar o carro atual. A segunda confirmação paga a diferença, troca o carro e reinicia a corrida. A inspeção não remove defeitos. A próxima oferta muda após terminar a corrida ou fechar a troca.

Para praticar, abra a pausa antes da largada e selecione **Treinar na ladeira**. Esse treino usa o carro da garagem e não paga prêmio. Com os dois polegares ocupados, deslize da embreagem para a direita para soltar o freio de mão. Se o cabo romper, o modo assistido fica indisponível e o engate exige acertar a rotação.

## Testes e exportação

Execute `bash testes/rodar.sh` no Linux. Com tela e áudio, execute também `godot --script testes/interface.gd` para exercitar a reprodução dos sons. Acrescente `-- --foto` para gravar capturas no diretório de dados do jogo.

Para Android, instale os modelos de exportação da mesma versão da Godot, configure o JDK e o SDK Android no editor e rode `mkdir -p build && godot --headless --export-release Android build/Giro.apk`. O preset ARM64 gera um pacote sem assinatura. Assine com o apksigner e valide com `apksigner verify` antes de instalar. Mantenha chaves de assinatura fora do repositório.

A fonte Barlow Condensed usa [SIL OFL](interface/OFL.txt). Os WAVs são sintéticos, com vozes temporárias geradas por eSpeak NG. Os scripts de geração são opcionais. O jogo não usa serviços externos.

## Validação em aparelho

Antes de considerar a meta de desempenho cumprida, medir o tempo de quadro no Android em modo de produção, com três veículos na ladeira, fumaça ligada e áudio ativo. Registrar modelo, GPU, resolução e percentis de tempo por quadro após aquecimento. A 60 FPS o orçamento é de 16,67 ms por quadro. Conferir o sentido da inclinação com o telefone em paisagem, o comportamento da vibração no ponto e o retorno do jogo depois de bloquear a tela.

A física é uma aproximação destinada ao jogo. O circuito e os parâmetros mecânicos são fictícios. Os tempos térmicos e de desgaste foram comprimidos. As falhas e os reparos não servem como instruções de manutenção ou direção de um veículo real.

[Resultados dos ensaios e limites desta versão](docs/validacao.md)
