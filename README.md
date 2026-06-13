# 🎮 Jogo da Forca Multiplayer

Projeto desenvolvido para a disciplina de **Redes de Computadores**.

O sistema implementa um **Jogo da Forca em rede**, utilizando comunicação via **Sockets TCP**. Um servidor central gerencia a partida enquanto até dois clientes podem se conectar e competir em tempo real.

---

## 🚀 Tecnologias Utilizadas

* Python
* Sockets TCP
* Threads
* Tkinter
* JSON

---

## 📁 Estrutura do Projeto

```text
forca-multiplayer/
│
├── cliente/
│   ├── dados/
│   │   ├── aleatorio.txt
│   │   ├── animais.txt
│   │   ├── comida.txt
│   │   ├── esportes.txt
│   │   ├── frutas.txt
│   │   ├── paises.txt
│   │   └── profissao.txt
│   │
│   ├── frontend/
│   │   └── front.py
│   │
│   └── servidor/
│       ├── servidor.py
│       ├── partida.py
│       └── protocolo.py
│
├── README.md
└── venv/
```

---

## ⚙️ Como Executar

Certifique-se de estar na raiz do projeto:

```bash
cd forca-multiplayer
```

### 1️⃣ Iniciando o Servidor

Abra um terminal e execute:

```bash
python cliente/servidor/servidor.py
```

Se tudo ocorrer corretamente, será exibida uma mensagem semelhante a:

```text
Servidor Competitivo Corrigido na porta 50000...
```

⚠️ Mantenha este terminal aberto durante toda a execução da partida.

---

### 2️⃣ Iniciando o Cliente

Abra um novo terminal e execute:

```bash
python cliente/frontend/front.py
```

Ao iniciar, a aplicação solicitará o IP do servidor.

#### Jogando no mesmo computador

Deixe o campo de IP vazio e confirme.

#### Jogando em computadores diferentes

Digite o IP da máquina onde o servidor está sendo executado.

---

## 👥 Testando com Dois Jogadores no Mesmo Computador

### Terminal 1 — Servidor

```bash
python cliente/servidor/servidor.py
```

### Terminal 2 — Jogador 1

```bash
python cliente/frontend/front.py
```

### Terminal 3 — Jogador 2

```bash
python cliente/frontend/front.py
```

Nos dois clientes, deixe o campo de IP vazio para utilizar:

```text
127.0.0.1
```

O primeiro cliente conectado será identificado como **Jogador 1** e o segundo como **Jogador 2**.

---

## 🎯 Funcionamento do Jogo

* O servidor escuta conexões na porta **50000**.
* Até **dois jogadores** podem participar simultaneamente.
* Cada jogador recebe um identificador único.
* A palavra é sorteada a partir dos arquivos presentes em `cliente/dados/`.
* Os clientes enviam tentativas de letras ao servidor.
* O servidor valida as jogadas e atualiza o estado da partida.
* As atualizações são enviadas em tempo real para todos os jogadores conectados.
* A rodada termina quando:

  * a palavra é descoberta; ou
  * um jogador atinge o limite de erros.

---

## 📌 Observações

* O servidor deve ser iniciado antes dos clientes.
* Caso utilize ambiente virtual, ative-o antes da execução.
* Dependendo da instalação do Python, pode ser necessário utilizar `python3` em vez de `python`.

---

## 👨‍💻 Equipe

Projeto desenvolvido para a disciplina de **Redes de Computadores** da **UFAL**.
