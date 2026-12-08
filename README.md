# Agente CIncreto
>Recife anos 70. Uma lenda urbana corre solta pelas ruas da cidade… E ela tem pernas. Muito cabeludas.
<p align="center">
  <img src="jogo/assets/capa/capa_agente_cincretov1.png" alt="Capa do jogo Agente CIncreto" width="1000">
</p>
Integrantes: Camila Alves Ribeiro, Flavio Noberto Marques de Santana, Eduardo Barbosa de Valença, Glucia Fleurie Kinkonda, Lucas Alves Barbosa e Lucas Araujo Ribeiro da Silva

## 🎮Sobre o jogo
Agente CIncreto é um jogo 2D em pixel art, desenvolvido em Python com a biblioteca PyGame que é inspirada na mecânica de Crossy Road e no universo do filme O Agente Secreto. Nele, o jogador assume o controle da Perna Cabeluda, famosa lenda urbana recifense, em uma aventura pelas ruas e cenários que remetem à cidade do Recife. 

O objetivo principal é conduzir o personagem por três fases distintas, avançando pelos cenários, atravessando ruas, desviando de obstáculos em movimento e coletando itens ao longo do percurso. Cada fase apresenta desafios próprios e níveis progressivos de dificuldade, até que a Perna Cabeluda alcance seu destino final: o Festival de Cannes, onde ela assiste ao filme ao lado de Wagner Moura e Kleber Mendonça Filho e recebe o prêmio que simboliza a conclusão de sua jornada.

## Equipe e contribuições
| Integrante | Responsabilidade |
| --- | --- |
| **Camila Alves** | Desenvolvimento do mapa, integração da dificuldade dos niveis e elaboração do relatório |
| **Lucas Araujo** | Estrutura principal do jogo, integração dos códigos, pixel art, animação do personagem, menus, sons, capa, implementação dos vídeos entre fases|
| **Lucas Alves** | Cenário, colisões e hitbox, inimigos e tela de narração, animação do vídeo |
| **Glucia Fleurie** | Sistema de vidas |
| **Flavio Noberto** | Sistema de coletáveis e movimentação da câmera |
| **Eduardo Barbosa** | - |

## Fases

| Fase | Cenário | Obstáculos | Descrição |
| :---: | --- | --- | --- |
| **1** | Centro de Informática (UFPE) | Estudantes de bicicleta e carros passando pelas ruas | A jornada começa no CIn. Fase mais tranquila, para o jogador aprender os controles. |
| **2** | Boa Viagem | Carros, ônibus, bicicletas e canais com troncos | A Perna desce na orla e atravessa a cidade, à noite, até o aeroporto. A dificuldade aumenta. |
| **3** | Cannes | Carros, bloquinho de carnaval, fotógrafos e fãs | A fase mais difícil: a Perna precisa atravessar as ruas de Cannes, onde até um bloquinho de carnaval apareceu, para chegar ao tapete vermelho. 

## Coletáveis

Os itens coletados vão para a **mochila**, que aparece no canto da tela com a quantidade de cada um. A mochila acompanha o jogador de uma fase para a outra e só é zerada no game over.

-  **Moeda:** Acumulativa. Usada para pagar a passagem de ônibus
-  **Cartão VEM (fase 1):** com ele e 5 moedas, recarrega a passagem na banca e pega o ônibus
-  **Passagem de avião (fase 2):** com ela e 10 moedas, embarca no aeroporto rumo a Cannes
-  **Bolo de rolo:** juntando 3, recupera uma vida
-  **Camisa da Pitombeira:** juntando 3, ganha um coração extra

## Mecânica

- **Movimentação:** Use as teclas de seta (↑ ↓ ← →) ou as teclas W, A, S, D para mover a Perna Cabeluda. A câmera sobe sozinha, então não fique para trás.
- **Vidas:** a Perna começa com 3. Perde uma ao encostar em um obstáculo ou ao sair da tela por baixo, e volta ao início da fase.
- **Game over:** quando as vidas acabam, a partida recomeça do zero.

## Arquitetura do Projeto  

## Ferramentas e Bibliotecas Utilizadas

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
| **opencv** | Abre arquivos de vídeo, lê os quadros e permite processar as imagens. |

## Conceitos da Disciplina Aplicados

### 🔹Programação Orientada a Objetos
O jogo é dividido em classes, como `Jogador`, `Inimigo`, `Coletavel`, `Mochila` e `Vidas`.

### 🔹Condicionais
Controlam as telas do jogo, as colisões e a coleta de itens.

### 🔹Laços de repetição
O `while` mantém o jogo rodando e os `for` percorrem inimigos e itens.

### 🔹Funções
Organizam ações como `iniciar_partida()`, `proxima_fase()` e `pausar()`.

### 🔹Listas e Dicionários
As listas guardam inimigos e itens na tela; os dicionários contam os coletáveis na `Mochila`.

### 🔹Tuplas
Armazenam posições na tela e cores no padrão RGB.

## Desafios, Erros e Lições Aprendidas
### Qual foi o maior erro cometido durante o projeto? Como vocês lidaram com ele?


### Qual foi o maior desafio enfrentado durante o projeto? Como vocês lidaram com ele?
O maior desafio foi aprender a usar o PyGame e o GitHub ao mesmo tempo em que desenvolvíamos o jogo, já que a maioria do grupo nunca tinha trabalhado com nenhum dos dois, além de conciliar os horários de seis pessoas com outras disciplinas e atividades. Para aprender o PyGame, construímos o jogo aos poucos, começamos apenas com a Perna em uma tela de fundo preto, se movendo em direções de 90 graus. Depois vieram o cenário com calçadas e ruas, os obstáculos, as colisões, a interface e a movimentação da tela. No GitHub, aprendemos na prática a manter um código principal e a usar branches para guardar versões funcionais. Já com os horários, dividimos as tarefas para que cada um avançasse no seu tempo e usamos o WhatsApp e o Discord para tirar dúvidas, combinar os checkpoints e mostrar progresso.

### Quais as lições aprendidas durante o projeto?

## Galeria do Projeto
<img width="1280" height="720" alt="image" src="https://github.com/user-attachments/assets/c6690199-8878-40f1-afd3-fbe7abe6a442" />
<img width="1280" height="720" alt="image" src="https://github.com/user-attachments/assets/eb33e7d2-0a75-4821-b08c-c5188713f309" />
<img width="1280" height="673" alt="image" src="https://github.com/user-attachments/assets/0cee21cd-b30b-4d13-85f5-327af22cac4b" />
<img width="1366" height="720" alt="image" src="https://github.com/user-attachments/assets/3074c8d6-7fc9-427c-b48e-f86e0a99af59" />



## Como Instalar e Rodar

Abra o **terminal do VS Code** (**Terminal → New Terminal**) e siga os passos:

1. Confira se tem o **Python 3.10 ou mais recente**:
 ```bash
   python --version
   ```
2. Clone o repositório e entre na pasta::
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
