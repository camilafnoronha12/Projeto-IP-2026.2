# Agente CIncreto
>Recife anos 70. Uma lenda urbana corre solta pelas ruas da cidade… E ela tem pernas. Muito cabeludas.
<p align="center">
  <img src="jogo/assets/capa/capa_agente_cincretov1.png" alt="Capa do jogo Agente CIncreto" width="1000">
</p>
Integrantes: Camila Alves Ribeiro, Flavio Noberto Marques de Santana, Eduardo Barbosa de Valença, Glucia Fleurie Kinkonda, Lucas Alves Barbosa e Lucas Araujo Ribeiro da Silva

## 🎮Sobre o jogo
Agente CIncreto é um jogo 2D em pixel art, desenvolvido em Python com a biblioteca PyGame que é inspirada na mecânica de Crossy Road e no universo do filme O Agente Secreto. Nele, o jogador assume o controle da Perna Cabeluda, famosa lenda urbana recifense, em uma aventura pelas ruas e cenários que remetem à cidade do Recife. 

O objetivo principal é conduzir o personagem por três fases distintas, avançando pelos cenários, atravessando ruas, desviando de obstáculos em movimento e coletando itens ao longo do percurso. Cada fase apresenta desafios próprios e níveis progressivos de dificuldade, até que a Perna Cabeluda alcance seu destino final: o Festival de Cannes, onde ela assiste ao filme ao lado de Wagner Moura e Kleber Mendonça Filho e recebe o prêmio que simboliza a conclusão de sua jornada.

## 👥Equipe e contribuições
| Integrante | Responsabilidade |
| --- | --- |
| **Camila Alves** | Desenvolvimento do mapa, integração da dificuldade dos niveis e elaboração do relatório |
| **Lucas Araujo** | Estrutura principal do jogo, integração dos códigos, pixel art, animação do personagem, menus, sons, capa, implementação dos vídeos entre fases|
| **Lucas Alves** | Cenário, colisões e hitbox, inimigos, tela de narração e animação do vídeo |
| **Glucia Fleurie** | Sistema de vidas |
| **Flavio Noberto** | Sistema de coletáveis e movimentação da câmera |
| **Eduardo Barbosa** | Coletável da fase 2 |

## 🗺️Fases

| Fase | Cenário | Obstáculos | Descrição |
| :---: | --- | --- | --- |
| **1** | Centro de Informática (UFPE) | Estudantes de bicicleta e carros passando pelas ruas | A jornada começa no CIn. Fase mais tranquila, para o jogador aprender os controles. |
| **2** | Boa Viagem | Carros, ônibus, bicicletas e canais com troncos | A Perna desce na orla e atravessa a cidade, à noite, até o aeroporto. A dificuldade aumenta. |
| **3** | Cannes | Limosines, cais com iates, lambretas e trens | A fase mais difícil: a Perna precisa atravessar as ruas de Cannes, onde até um bloquinho de carnaval apareceu, para chegar ao tapete vermelho. 

## 🎒 Coletáveis

Mais do que pontuação, os coletáveis do Agente CIncreto fazem parte da história: são eles que permitem à Perna Cabeluda avançar de uma fase para a outra. Tudo o que ela pega vai para a **mochila**, que mostra na tela a quantidade de cada item.

| | Coletável | Função |
| :---: | --- | --- |
| <img src="jogo/assets/prints/coletaveis/moeda.png" width="36"> | Moeda | Paga as passagens: 5 para o ônibus e 10 para o avião |
| <img src="jogo/assets/prints/coletaveis/cartao_vem.png" width="40"> | Cartão VEM | Necessário para recarregar a passagem e pegar o ônibus na fase 1 |
| <img src="jogo/assets/prints/coletaveis/bolo_de_rolo.png" width="36"> | Bolo de rolo | Juntando 3, recupera uma vida |
| <img src="jogo/assets/prints/coletaveis/camisa_pitombeira.png" width="36"> | Camisa da Pitombeira | Juntando 3, ganha um coração extra |
| <img src="jogo/assets/prints/coletaveis/passaporte.png" width="30"> | Passaporte | Necessário para embarcar no aeroporto na fase 2 |
| <img src="jogo/assets/prints/coletaveis/passagem_aviao.png" width="40"> | Passagem de avião | Garante a viagem até Cannes |
| <img src="jogo/assets/prints/coletaveis/smoking.png" width="36"> | Smoking | Permite que a Perna entre no Festival de Cannes |

## ⚙️Mecânica

- **Movimentação:** Use as teclas de seta (↑ ↓ ← →) ou as teclas W, A, S, D para mover a Perna Cabeluda. A câmera sobe sozinha, então não fique para trás.
- **Vidas:** a Perna começa com 3. Perde uma ao encostar em um obstáculo ou ao sair da tela por baixo, e volta ao início da fase.
- **Game over:** quando as vidas acabam, a partida recomeça do zero.

## 🧱Arquitetura do Projeto  

O jogo foi organizado de forma modular, seguindo a Orientação a Objetos: cada arquivo cuida de uma parte do jogo, e o `AgenteCIncreto.py` integra todos eles.

```
Projeto-IP-2026.2/
├── README.md
└── jogo/
    ├── AgenteCIncreto.py    # arquivo principal: loop do jogo, telas, jogador e obstáculos
    ├── mapa.py              # classe Mapa e fase 1 (UFPE)
    ├── fase_boa_viagem.py   # fase 2 (Boa Viagem), herda de Mapa
    ├── fase_cannes.py       # fase 3 (Cannes), herda de Mapa
    ├── coletaveis.py        # itens, mochila e banca de recarga
    ├── vidas.py             # sistema de vidas
    ├── narracao.py          # textos da história entre as fases
    ├── sons.py              # efeitos sonoros e músicas
    ├── video.py             # cutscenes entre as fases
    └── assets/              # imagens, sons, vídeos e capa
```

### Estrutura do código

- **Loop principal:** o `AgenteCIncreto.py` inicia o PyGame, abre a janela de 1366 x 720 e roda o loop do jogo a 60 FPS. A cada quadro, ele lê o teclado, move a Perna e os obstáculos, testa as colisões e redesenha a tela.
- **Máquina de estados:** uma variável guarda a tela atual (menu, narração, jogo, pausa, game over, vídeo ou vitória), e o loop decide o que mostrar com base nela.
- **Classes:** cada elemento do jogo é um objeto, como `Jogador`, `Inimigo`, `Coletavel`, `Mochila` e `Vidas`, com seus próprios atributos e métodos.
- **Fases por herança:** a classe `Mapa` monta o cenário em faixas a partir de uma lista de letras (rua, calçada, ciclovia...). As fases 2 e 3 herdam dela e só acrescentam o que têm de diferente, como os canais com troncos e a marina com iates.
- **Colisões:** feitas com os retângulos do PyGame (`Rect`), usando uma hitbox ajustada ao pé da Perna.


## 🛠️Ferramentas e Bibliotecas Utilizadas

| Ferramenta | Justificativa de uso |
| --- | --- |
| **Python** | Linguagem exigida pela disciplina, de sintaxe simples e com bom suporte a orientação a objetos. |
| **PyGame** | Biblioteca principal do jogo: janela, desenho na tela, teclado, colisões, textos, controle de FPS e sons. Escolhida por ser a mais usada para jogos 2D em Python, fácil de aprender e bem documentada. |
| **random** | Gera a aleatoriedade do jogo, como o surgimento dos carros e a distribuição dos itens pelo mapa. |
| **math** | Usada para cálculos matemáticos de forma simples, como nas animações dos coletáveis. |
| **os** | Organiza os caminhos dos arquivos de imagem e som, para o jogo rodar em qualquer computador. |
| **VS Code** | Editor usado para escrever, rodar e testar o código, com terminal integrado e integração com o Git. |
| **Git e GitHub** | Utilizados para o controle de versão e colaboração da equipe, com histórico das alterações e uso de branches para integrar as partes de cada um. |
| **Krita** | Programa Open source de desenho, usado para criação de pixel art do personagem e dos obstáculos. |
| **openCV** | Abre arquivos de vídeo, lê os quadros e permite processar as imagens. |

## 📚Conceitos da Disciplina Aplicados

### 🔹Programação Orientada a Objetos
O jogo é dividido em classes, como `Jogador`, `Inimigo`, `Coletavel`, `Mochila` e `Vidas`  cada uma em seu módulo.

### 🔹Condicionais
Controlam as telas do jogo, as colisões e a coleta de itens (`AgenteCIncreto.py`).

### 🔹Laços de repetição
O `while` mantém o jogo rodando e os `for` percorrem inimigos e itens (`AgenteCIncreto.py`).

### 🔹Funções
Organizam ações como `iniciar_partida()`, `proxima_fase()` e `pausar()` (`AgenteCIncreto.py`).

### 🔹Listas e Dicionários
As listas guardam inimigos e itens na tela; os dicionários contam os coletáveis na mochila (`coletaveis.py`).

### 🔹Tuplas
Armazenam posições na tela e cores no padrão RGB, como as cores de luz da fase noturna em `fase_boa_viagem.py`.

## 🧩Desafios, Erros e Lições Aprendidas

### Qual foi o maior erro cometido durante o projeto? Como vocês lidaram com ele?
Nosso maior erro foi subestimar o tempo necessário para desenvolver o jogo. O início do projeto coincidiu com as provas do fim do período, o que atrasou o começo da programação, e algumas etapas, como integrar os sistemas de vidas e coletáveis ao código principal e fazer a cutscene entre as fases funcionar, levaram mais tempo do que esperávamos. Com isso, as metas definidas em cada checkpoint foram sendo adiadas, principalmente o início da terceira fase. Para lidar com isso, priorizamos as funcionalidades essenciais de cada fase, reorganizamos as metas a cada checkpoint e dividimos melhor as tarefas entre os integrantes para avançar em paralelo.

### Qual foi o maior desafio enfrentado durante o projeto? Como vocês lidaram com ele?
O maior desafio foi aprender a usar o PyGame e o GitHub ao mesmo tempo em que desenvolvíamos o jogo, já que a maioria do grupo nunca tinha trabalhado com nenhum dos dois, além de conciliar os horários de seis pessoas com outras disciplinas e atividades. Para aprender o PyGame, construímos o jogo aos poucos: começamos apenas com a Perna em uma tela de fundo preto, se movendo em direções de 90 graus. Depois vieram o cenário com calçadas e ruas, os obstáculos, as colisões, a interface e a movimentação da tela. No GitHub, aprendemos na prática a manter um código principal e a usar branches e pull requests para integrar as partes de cada um. Já com os horários, dividimos as tarefas para que cada um avançasse no seu tempo e usamos o WhatsApp e o Discord para tirar dúvidas, combinar os checkpoints e mostrar o progresso.

### Quais as lições aprendidas durante o projeto?
Além de aprofundar nossos conhecimentos em Python e Orientação a Objetos, aprendemos a planejar o projeto de forma mais realista, reservando tempo para imprevistos e para a integração das partes. Também percebemos a importância de integrar e testar o código com frequência, de comunicar ao grupo o que cada um alterou e de guardar versões funcionais do jogo em branches separadas. Por fim, a importância do trabalho em equipe ficou evidente ao longo do projeto, com os integrantes sempre dispostos a ajudar uns aos outros nas tarefas e nas dificuldades que foram surgindo.

### Desafios técnicos
- **Integração de módulos:** fazer os sistemas desenvolvidos separadamente funcionarem juntos, como as vidas e os coletáveis, que chegaram a fazer o jogo fechar sozinho.
- **Colisões e hitbox:** ajustar a área de colisão da Perna, dos veículos e dos troncos do canal para que as colisões fossem justas.
- **Recursos multimídia:** organizar os caminhos de imagens e sons e reproduzir a cutscene entre as fases com o OpenCV, que também apresentou funcionamento inconsistente no Linux.
- **Dificuldade e balanceamento:** ajustar a velocidade dos obstáculos e distribuir os coletáveis para criar uma progressão de dificuldade entre as fases.

## 🖼️Galeria do Projeto
<img width="1280" height="720" alt="image" src="https://github.com/user-attachments/assets/c6690199-8878-40f1-afd3-fbe7abe6a442" />
<img width="1280" height="720" alt="image" src="https://github.com/user-attachments/assets/eb33e7d2-0a75-4821-b08c-c5188713f309" />
<img width="1280" height="673" alt="image" src="https://github.com/user-attachments/assets/0cee21cd-b30b-4d13-85f5-327af22cac4b" />
<img width="1366" height="720" alt="image" src="https://github.com/user-attachments/assets/3074c8d6-7fc9-427c-b48e-f86e0a99af59" />
<img width="1917" height="1055" alt="Captura de tela 2026-12-10 135504" src="https://github.com/user-attachments/assets/6e95ea7b-c87e-42ba-b593-429e0da84553" />



## 🕹️Como Instalar e Rodar

Abra o **terminal do VS Code** (**Terminal → New Terminal**) e siga os passos:

1. Confira se tem o **Python 3.10 ou mais recente**:
 ```bash
   python --version
   ```
2. Clone o repositório e entre na pasta:
   ```bash
   git clone https://github.com/camilafnoronha12/Projeto-IP-2026.2.git
   cd Projeto-IP-2026.2
   ```
3. Instale as bibliotecas **Pygame CE** (usada para rodar o jogo) e **OpenCV** (usada para os vídeos entre as fases)::
   ```bash
   pip install pygame-ce opencv-python
   ```
   > Use o `pygame-ce` em vez do `pygame` comum, que dá erro nas versões mais novas do Python. Se já tiver o `pygame` instalado, remova antes com `pip uninstall pygame`.
4. Rode o jogo:
   ```bash
   python jogo/AgenteCIncreto.py
   ```
