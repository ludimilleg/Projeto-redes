import os
import random

class Partida:
    def __init__(self):
        self.categoria = ""
        self.palavra = self.sortear_palavra()
        self.estado = ["_" for _ in self.palavra]

    def sortear_palavra(self):
        # 1. Encontra onde a pasta dados está de verdade
        DIRETORIO_SCRIPT = os.path.dirname(os.path.abspath(__file__))
        PASTA_DADOS = os.path.abspath(os.path.join(DIRETORIO_SCRIPT, "..", "dados"))
        
        # 2. Se a pasta dados não existir por algum motivo, cria uma de segurança
        if not os.path.exists(PASTA_DADOS):
            os.makedirs(PASTA_DADOS)
            
        # 3. Escaneia a pasta e pega os arquivos de texto reais que estão lá dentro
        arquivos_disponiveis = [f for f in os.listdir(PASTA_DADOS) if f.endswith('.txt')]
        
        # 4. Caso a pasta esteja vazia (bug de sincronização), cria um arquivo de emergência
        if not arquivos_disponiveis:
            fallback_path = os.path.join(PASTA_DADOS, "geral.txt")
            with open(fallback_path, "w", encoding="utf-8") as f:
                f.write("computador\nredes\nprotocolo\nroteador\n")
            arquivos_disponiveis = ["geral.txt"]
            
        # 5. Sorteia um arquivo real da lista
        arquivo_sorteado = random.choice(arquivos_disponiveis)
        self.categoria = arquivo_sorteado.replace(".txt", "").upper()
        
        path = os.path.join(PASTA_DADOS, arquivo_sorteado)

        # 6. Lê as palavras do arquivo
        with open(path, "r", encoding="utf-8") as arquivo:
            palavras = [linha.strip().lower() for row in arquivo if (linha := row.strip())]
            
        # Se o arquivo sorteado estiver vazio por acaso, usa uma lista padrão
        if not palavras:
            palavras = ["computador", "servidor", "cliente", "socket"]
        
        return random.choice(palavras)
