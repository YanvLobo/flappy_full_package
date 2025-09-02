
# 🕹️ Flappy Power-Ups

## 📑 Informações do Projeto
**Desenvolvedor:** Yan Vieira Lobo
**Curso:** Análise e Desenvolvimento de Sistemas  
**Disciplina:** Desenvolvimento de Jogos  
**Motor:** Pygame-CE (ou Pygame)  
**Linguagem:** Python  

---

## 🎮 Sobre o Jogo
**Flappy Power-Ups (Sprites Edition)** é um jogo no estilo **Flappy Bird**, em que o jogador controla um pássaro e deve atravessar os espaços entre canos, acumulando pontos.  

O diferencial são os **power-ups**, sprites personalizados e uma experiência mais rica, com menu inicial atrativo, HUD informativo e tela de ajuda integrada.  

---

## ✨ Características Principais
- **Sistema de Power-ups:** 3 tipos com efeitos únicos  
- **Sprites:** pássaro animado, canos, nuvens, chão e fundo  
- **IA Simples dos Obstáculos:** geração infinita de canos com dificuldade progressiva  
- **Sistema de Pontuação:** recorde salvo em arquivo local (`best_score.json`)  
- **Interface Moderna:** tela inicial, tela de instruções, HUD e tela de Game Over  
- **Áudio:** música de fundo e efeitos sonoros para ações do jogador  

---

## 🚀 Como Iniciar o Jogo

### Pré-requisitos
- Python 3.9+ instalado  
- Pygame-CE (recomendado) ou Pygame  
- Sistema Operacional: Windows, Linux ou macOS  

### 🔧 Instalação  

**Passo 1: Verificar Python**
```bash
python --version
# Deve mostrar Python 3.9 ou superior
````

**Passo 2: Instalar Pygame-CE**

```bash
pip install pygame-ce
```

*(ou `pip install pygame` se preferir a versão original)*

**Passo 3: Baixar o Projeto**

```bash
git clone [URL_DO_REPOSITORIO]
cd flappy-powerups
```

**Passo 4: Verificar Estrutura**

```bash
flappy-powerups/
├── flappy_powerups.py   # Arquivo principal
├── assets/              # Recursos do jogo
│   ├── sfx/             # Sons
│   └── music/           # Música
└── README.md
```

---

## 🎮 Executando o Jogo

**Método Simples:**

```bash
python flappy_powerups.py
```

**Método com Verificação:**

```bash
pip install -r requirements.txt
python flappy_powerups.py
```

---

## 🎮 Controles do Jogo

**Controles Principais**

* **ESPAÇO** ou **Clique/Toque**: o pássaro voa
* **I**: abre a tela de instruções
* **H**: abre/fecha o painel de buffs
* **R**: reinicia após Game Over
* **ESC**: volta ao menu

---

## 🎁 Sistema de Power-ups

O jogo possui **3 tipos de power-ups** que aparecem junto dos canos:

🔵 **Escudo**

* Duração: até colidir em 1 cano
* Efeito: protege de uma colisão

⭐ **Estrela**

* Duração: 5 segundos
* Efeito: pontos x2

🪶 **Pena Dourada**

* Duração: 3 segundos
* Efeito: reduz a gravidade, facilitando o controle

---

## 🎵 Sistema de Áudio

* **Música de fundo:** `assets/music/bgm.wav` (loop contínuo, volume 35%)

**Efeitos sonoros:**

* `flap.wav` → bater asas
* `score.wav` → pontuação
* `power.wav` → power-up coletado
* `hit.wav` → colisão

*(Se os arquivos não estiverem presentes, o jogo funciona normalmente sem som)*

---

## 🛠️ Solução de Problemas

**Erro: "pygame module not found"**

```bash
pip install pygame-ce
```

**Erro: "File not found"**

* Verifique se a pasta `assets/` está presente e contém `sprites/`, `sfx/` e `music/`.

**Música não toca**

* Verifique se o arquivo `bgm.wav` está em `assets/music/`.
* Ajuste o volume do sistema.

**Jogo muito lento**

* Feche outros programas pesados.
* Verifique se o Python e o Pygame estão atualizados.
* Reduza a resolução em `flappy_powerups.py` (variáveis `WIDTH` e `HEIGHT`).

---

## 📂 Estrutura do Projeto

```bash
flappy-powerups/
├── flappy_powerups.py   # Código principal
├── src/                 # (opcional, se expandir o projeto)
├── assets/              # Recursos
│   ├── sprites/         # PNGs do pássaro, canos, nuvens, etc.
│   ├── sfx/             # WAVs de efeitos
│   └── music/           # Música de fundo
├── requirements.txt     # Dependências Python
└── README.md            # Este arquivo
```

---

## 🎯 Objetivos do Jogo

* Passar pelo maior número possível de canos
* Coletar power-ups para vantagens temporárias
* Superar sua melhor pontuação

---

## 🏆 Sistema de Pontuação

* **+1 ponto** por cano ultrapassado
* **+2 pontos** com Estrela ativa
* Recorde salvo automaticamente em `best_score.json`

---

## 📞 Suporte

Se encontrar problemas ou tiver dúvidas:

* Verifique se seguiu todos os passos de instalação
* Consulte a seção **"Solução de Problemas"**
* Confirme se a versão do Python e Pygame está correta

---

## 🎮 Divirta-se jogando **Flappy Power-Ups** 🐦



