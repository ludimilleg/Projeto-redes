diff --git a/c:\3Periodo\RedesDeComputadores\projeto-redes\forca-multiplayer\README.md b/c:\3Periodo\RedesDeComputadores\projeto-redes\forca-multiplayer\README.md
new file mode 100644
--- /dev/null
+++ b/c:\3Periodo\RedesDeComputadores\projeto-redes\forca-multiplayer\README.md
@@ -0,0 +1,119 @@
+# Jogo da Forca Multiplayer
+
+Projeto de **Jogo da Forca em Rede**, desenvolvido para a disciplina de **Redes de Computadores**.
+
+O jogo funciona em modo competitivo: um servidor mantém a partida e até dois clientes se conectam para jogar.
+
+## Tecnologias
+
+- Python
+- Sockets TCP
+- Threads
+- Tkinter
+- JSON
+
+## Estrutura do projeto
+
+```text
+forca-multiplayer/
+│
+├── cliente/
+│   ├── dados/
+│   │   ├── aleatorio.txt
+│   │   ├── animais.txt
+│   │   ├── comida.txt
+│   │   ├── esportes.txt
+│   │   ├── frutas.txt
+│   │   ├── paises.txt
+│   │   └── profissao.txt
+│   │
+│   ├── frontend/
+│   │   └── front.py
+│   │
+│   └── servidor/
+│       ├── servidor.py
+│       ├── partida.py
+│       └── protocolo.py
+│
+├── README.md
+└── venv/
+```
+
+## Como executar
+
+Abra os terminais sempre na raiz do projeto:
+
+```bash
+cd forca-multiplayer
+```
+
+### 1. Executando o servidor
+
+Em um terminal, execute:
+
+```bash
+python cliente/servidor/servidor.py
+```
+
+Se tudo ocorrer corretamente, será exibida uma mensagem semelhante a:
+
+```text
+Servidor Competitivo Corrigido na porta 50000...
+```
+
+Mantenha este terminal aberto durante toda a execução do jogo.
+
+### 2. Executando o cliente
+
+Abra um novo terminal na raiz do projeto e execute:
+
+```bash
+python cliente/frontend/front.py
+```
+
+Ao iniciar, o cliente pedirá o IP do servidor.
+
+- Para jogar no mesmo computador, deixe o campo vazio e confirme.
+- Para jogar em computadores diferentes na mesma rede, digite o IP da máquina onde o servidor está rodando.
+
+### 3. Rodando com dois jogadores no mesmo PC
+
+Para testar localmente com dois jogadores:
+
+1. Abra um terminal e rode o servidor:
+
+```bash
+python cliente/servidor/servidor.py
+```
+
+2. Abra outro terminal e rode o primeiro cliente:
+
+```bash
+python cliente/frontend/front.py
+```
+
+3. Abra um terceiro terminal e rode o segundo cliente:
+
+```bash
+python cliente/frontend/front.py
+```
+
+Nos dois clientes, deixe o campo de IP vazio para conectar em `127.0.0.1`.
+
+O primeiro cliente conectado será o **Jogador 1** e o segundo será o **Jogador 2**.
+
+## Funcionamento
+
+- O servidor escuta conexões na porta `50000`.
+- O servidor aceita até dois jogadores simultaneamente.
+- Cada jogador recebe um identificador.
+- A palavra é sorteada a partir dos arquivos da pasta `cliente/dados/`.
+- Os clientes enviam letras ao servidor.
+- O servidor atualiza o estado da partida e envia as mudanças para os jogadores.
+- A rodada termina quando a palavra é descoberta ou quando algum jogador atinge o limite de erros.
+
+## Observações
+
+- O servidor deve ser iniciado antes dos clientes.
+- Se estiver usando ambiente virtual, ative o `venv` antes de executar os comandos.
+- Em alguns sistemas, pode ser necessário usar `python3` no lugar de `python`.
