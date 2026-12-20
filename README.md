# Giro de Rua

Protótipo de direção em português brasileiro. O Atlas 1.6 Mi tem tração dianteira, câmbio de cinco marchas, massa de 985 kg e não tem ABS. Os parâmetros são estimativas de projeto. A pista fictícia de Vila Nova tem 798 m.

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

[Godot Easy Vehicle Physics](https://github.com/DAShoe1/Godot-Easy-Vehicle-Physics) de David Shoemaker e colaboradores, revisão c392257f54f6ca537dc10bc5badad0c060f18982. Scripts de veículo e roda sob [MIT](addons/gevp/LICENSE). Alteração local para desligar ABS dianteiro quando o tempo de pulso é zero. Motor [Godot](https://godotengine.org/license/).
