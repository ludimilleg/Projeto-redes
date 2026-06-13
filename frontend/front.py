import socket
import threading
import json
import tkinter as tk
from tkinter import messagebox, simpledialog

PORT = 50000

class EnforqICCliente:
    def __init__(self, root):
        self.root = root
        self.root.title("EnforqIC - Jogo da Forca")
        self.root.geometry("600x650")
        self.root.configure(bg="#b8dff5")
        
        self.soc = None
        
        # 1. Pergunta o IP do servidor ao utilizador antes de abrir a janela principal
        self.host = self.pedir_ip_servidor()
        
        self.create_widgets()
        
        # Inicia a conexão com o IP escolhido
        threading.Thread(target=self.conectar_servidor, daemon=True).start()

    def pedir_ip_servidor(self):
        # Abre uma caixa de diálogo a pedir o IP
        ip = simpledialog.askstring(
            "Conexão", 
            "Digite o IP do Servidor:\n(Deixe em branco para usar o seu próprio PC)",
            parent=self.root
        )
        # Se o utilizador não digitar nada ou cancelar, usa o IP local padrão
        if not ip or ip.strip() == "":
            return '127.0.0.1'
        return ip.strip()

    def create_widgets(self):
        self.label_logo = tk.Label(self.root, text="EnforqIC", font=("Nunito", 24, "bold"), bg="#b8dff5", fg="#1a1a1a")
        self.label_logo.pack(pady=10)

        self.frame_categoria = tk.Frame(self.root, bg="#fffbe8", bd=2, relief="groove")
        self.frame_categoria.pack(fill="x", padx=20, pady=5)
        
        self.label_cat_title = tk.Label(self.frame_categoria, text="CATEGORIA:", font=("Nunito", 10, "bold"), bg="#fffbe8", fg="#888")
        self.label_cat_title.pack()
        self.label_categoria = tk.Label(self.frame_categoria, text="AGUARDANDO...", font=("Nunito", 16, "bold"), bg="#fffbe8", fg="#22a84a")
        self.label_categoria.pack()

        self.frame_players = tk.Frame(self.root, bg="#b8dff5")
        self.frame_players.pack(fill="x", padx=20, pady=10)
        
        self.label_p1_erros = tk.Label(self.frame_players, text="Erros Coletivos: 0/6", font=("Nunito", 14, "bold"), bg="#b8dff5", fg="#a855f7")
        self.label_p1_erros.pack(side="center")

        self.label_palavra = tk.Label(self.root, text="_ _ _ _ _", font=("Consolas", 28, "bold"), bg="#b8dff5", fg="#1a1a1a")
        self.label_palavra.pack(pady=30)

        self.frame_teclado = tk.Frame(self.root, bg="#b8dff5")
        self.frame_teclado.pack(pady=10)
        
        self.botoes_teclado = {}
        letras = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        
        for index, letra in enumerate(letras):
            row = index // 9
            col = index % 9
            btn = tk.Button(self.frame_teclado, text=letra, font=("Nunito", 12, "bold"), width=4, height=2,
                            command=lambda l=letra: self.enviar_chute(l), bg="#f5ede0", activebackground="#d4b896")
            btn.grid(row=row, column=col, padx=3, pady=3)
            self.botoes_teclado[letra.lower()] = btn

        self.label_status = tk.Label(self.root, text=f"A tentar ligar a {self.host}...", font=("Nunito", 10), bg="#ef4444", fg="white")
        self.label_status.pack(fill="x", side="bottom")

    def conectar_servidor(self):
        try:
            self.soc = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.soc.connect((self.host, PORT))
            self.label_status.config(text=f"Ligado a {self.host}! A aguardar o início...", bg="#22a84a")
            
            buffer = ""
            while True:
                dados = self.soc.recv(1024)
                if not dados:
                    break
                
                buffer += dados.decode('utf-8')
                while "\n" in buffer:
                    linha, buffer = buffer.split("\n", 1)
                    if linha.strip():
                        pacote = json.loads(linha)
                        self.root.after(0, self.processar_dados_servidor, pacote)
                        
        except Exception as e:
            self.label_status.config(text=f"Erro de conexão com {self.host}: {e}", bg="#ef4444")
            messagebox.showerror("Erro", f"Não foi possível conectar ao servidor no IP: {self.host}")

    def processar_dados_servidor(self, pacote):
        tipo = pacote.get("tipo")
        
        if tipo == "ESTADO":
            categoria = pacote.get("categoria", "").upper()
            estado_palavra = pacote.get("estado", [])
            erros_totais = pacote.get("erros", 0)
            letras_usadas = pacote.get("letras_usadas", [])
            
            self.label_categoria.config(text=categoria)
            self.label_palavra.config(text=" ".join(estado_palavra).upper())
            self.label_p1_erros.config(text=f"Erros Coletivos: {erros_totais}/6")
            
            for letra in letras_usadas:
                if letra in self.botoes_teclado:
                    self.botoes_teclado[letra].config(state="disabled", bg="#ccc")
                    
        elif tipo == "FIM":
            resultado = pacote.get("resultado")
            palavra = pacote.get("palavra", "").upper()
            
            if "VITORIA" in resultado:
                msg = f"Parabéns! A palavra foi adivinhada: {palavra}"
                title = "Vitória!"
            else:
                msg = f"Vocês perderam! A palavra correta era: {palavra}"
                title = "Fim de Jogo"
                
            messagebox.showinfo(title, msg)
            self.resetar_interface()

    def enviar_chute(self, letra):
        if self.soc:
            try:
                msg_chute = {"comando": "CHUTAR", "letra": letra.lower()}
                self.soc.sendall((json.dumps(msg_chute) + "\n").encode('utf-8'))
            except Exception as e:
                print(f"Erro ao enviar: {e}")

    def resetar_interface(self):
        for btn in self.botoes_teclado.values():
            btn.config(state="normal", bg="#f5ede0")
        self.label_categoria.config(text="PRÓXIMA RODADA...")
        self.label_palavra.config(text="_ _ _ _ _")
        self.label_p1_erros.config(text="Erros Coletivos: 0/6")

if __name__ == "__main__":
    root = tk.Tk()
    app = EnforqICCliente(root)
    root.mainloop()
