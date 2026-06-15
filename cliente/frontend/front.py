import socket
import threading
import tkinter as tk
from tkinter import messagebox, simpledialog
import protocolo

PORT = 50000

ESTADOS_FORCA = [
    "  +---+\n  |   |\n      |\n      |\n      |\n=======",
    "  +---+\n  |   |\n  O   |\n      |\n      |\n=======",
    "  +---+\n  |   |\n  O   |\n  |   |\n      |\n=======",
    "  +---+\n  |   |\n  O   |\n /|   |\n      |\n=======",
    "  +---+\n  |   |\n  O   |\n /|\\  |\n      |\n=======",
    "  +---+\n  |   |\n  O   |\n /|\\  |\n /    |\n=======",
    "  +---+\n  |   |\n  O   |\n /|\\  |\n / \\  |\n======="
]


class EnforqICCliente:
    def __init__(self, root):
        self.root = root
        self.root.title("EnforqIC - Arena Versus")
        self.root.geometry("900x700")
        self.root.configure(bg="#f3f4f6")

        self.soc = None
        self.meu_id = None
        self.host = self.pedir_ip_servidor()

        self.create_widgets()
        threading.Thread(target=self.conectar_servidor, daemon=True).start()

    def pedir_ip_servidor(self):
        ip = simpledialog.askstring("Conexão", "Digite o IP do Servidor (vazio para local):", parent=self.root)
        return ip.strip() if ip and ip.strip() != "" else '127.0.0.1'

    def create_widgets(self):
        # ── TOPO ──────────────────────────────────────────────────────────────
        self.frame_topo = tk.Frame(self.root, bg="#1e293b", padx=10, pady=10)
        self.frame_topo.pack(fill="x")

        tk.Label(self.frame_topo, text="ENFORQIC - MODO VERSUS",
                 font=("Arial", 20, "bold"), fg="#ffffff", bg="#1e293b").pack()

        self.label_identificacao = tk.Label(self.frame_topo,
                 text="Identificando jogador...",
                 font=("Arial", 12, "bold"), fg="#94a3b8", bg="#1e293b")
        self.label_identificacao.pack()

        self.frame_botoes = tk.Frame(self.frame_topo, bg="#1e293b")
        self.frame_botoes.pack(pady=5)

        self.btn_pular = tk.Button(self.frame_botoes, text="Votar para Pular",
                 font=("Arial", 9, "bold"), bg="#f59e0b", fg="white",
                 cursor="hand2", command=self.votar_pular)
        self.btn_pular.pack(side="left", padx=10)

        self.btn_sair = tk.Button(self.frame_botoes, text="Abandonar Partida",
                 font=("Arial", 9, "bold"), bg="#b91c1c", fg="white",
                 cursor="hand2", command=self.desistir_e_sair)
        self.btn_sair.pack(side="left", padx=10)

        # ── CATEGORIA ─────────────────────────────────────────────────────────
        self.frame_cat = tk.Frame(self.root, bg="#fef08a", bd=1, relief="solid")
        self.frame_cat.pack(fill="x", padx=20, pady=10)

        self.label_categoria = tk.Label(self.frame_cat,
                 text="AGUARDANDO CONEXÃO...",
                 font=("Arial", 14, "bold"), bg="#fef08a", fg="#854d0e")
        self.label_categoria.pack(pady=5)

        # ── ARENAS ────────────────────────────────────────────────────────────
        self.frame_arenas = tk.Frame(self.root, bg="#f3f4f6")
        self.frame_arenas.pack(fill="x", padx=20)

        self.arena_p1 = tk.Frame(self.frame_arenas, bg="#fee2e2",
                 bd=2, relief="groove", width=280, height=220)
        self.arena_p1.pack(side="left", expand=False, fill="both", padx=5)
        self.arena_p1.pack_propagate(False)

        tk.Label(self.arena_p1, text="JOGADOR 1 (VERMELHO)",
                 font=("Arial", 11, "bold"), bg="#fee2e2", fg="#991b1b").pack(pady=2)
        self.txt_forca_p1 = tk.Label(self.arena_p1, text=ESTADOS_FORCA[0],
                 font=("Consolas", 12), bg="#fee2e2", fg="#1a1a1a", justify="left")
        self.txt_forca_p1.pack()
        self.label_erros_p1 = tk.Label(self.arena_p1, text="Erros: 0/6",
                 font=("Arial", 12, "bold"), bg="#fee2e2", fg="#991b1b")
        self.label_erros_p1.pack(side="bottom", pady=2)

        self.frame_hist = tk.Frame(self.frame_arenas, bg="#f3f4f6", width=240, height=220)
        self.frame_hist.pack(side="left", fill="both", padx=5)
        self.frame_hist.pack_propagate(False)
        tk.Label(self.frame_hist, text="LOG DE JOGADAS",
                 font=("Arial", 9, "bold"), bg="#f3f4f6", fg="#64748b").pack()
        self.txt_log = tk.Text(self.frame_hist, font=("Consolas", 9),
                 bg="#ffffff", state="disabled")
        self.txt_log.pack(fill="both", expand=True)

        self.arena_p2 = tk.Frame(self.frame_arenas, bg="#dbeafe",
                 bd=2, relief="groove", width=280, height=220)
        self.arena_p2.pack(side="right", expand=False, fill="both", padx=5)
        self.arena_p2.pack_propagate(False)

        tk.Label(self.arena_p2, text="JOGADOR 2 (AZUL)",
                 font=("Arial", 11, "bold"), bg="#dbeafe", fg="#1e40af").pack(pady=2)
        self.txt_forca_p2 = tk.Label(self.arena_p2, text=ESTADOS_FORCA[0],
                 font=("Consolas", 12), bg="#dbeafe", fg="#1a1a1a", justify="left")
        self.txt_forca_p2.pack()
        self.label_erros_p2 = tk.Label(self.arena_p2, text="Erros: 0/6",
                 font=("Arial", 12, "bold"), bg="#dbeafe", fg="#1e40af")
        self.label_erros_p2.pack(side="bottom", pady=2)

        # ── PALAVRA ───────────────────────────────────────────────────────────
        self.frame_palavra = tk.Frame(self.root, bg="#f3f4f6")
        self.frame_palavra.pack(fill="x", pady=15)

        self.label_palavra = tk.Label(self.frame_palavra,
                 text="_ _ _ _ _",
                 font=("Consolas", 32, "bold"), bg="#f3f4f6", fg="#0f172a")
        self.label_palavra.pack(expand=True)

        # ── TECLADO ───────────────────────────────────────────────────────────
        self.frame_teclado = tk.Frame(self.root, bg="#f3f4f6")
        self.frame_teclado.pack(pady=5)

        self.botoes_teclado = {}
        for index, letra in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ"):
            btn = tk.Button(self.frame_teclado, text=letra,
                    font=("Arial", 11, "bold"), width=4, height=2,
                    command=lambda l=letra: self.enviar_chute(l),
                    bg="#e5e7eb", activebackground="#cbd5e1")
            btn.grid(row=index // 9, column=index % 9, padx=2, pady=2)
            self.botoes_teclado[letra.lower()] = btn

        # ── STATUS ────────────────────────────────────────────────────────────
        self.label_status = tk.Label(self.root, text="Conectando...",
                 font=("Arial", 10), bg="#ef4444", fg="white")
        self.label_status.pack(fill="x", side="bottom")

    # ── LOG ───────────────────────────────────────────────────────────────────
    def log(self, mensagem):
        self.txt_log.config(state="normal")
        self.txt_log.insert(tk.END, mensagem + "\n")
        self.txt_log.see(tk.END)
        self.txt_log.config(state="disabled")

    # ── CONEXÃO ───────────────────────────────────────────────────────────────
    def conectar_servidor(self):
        try:
            self.soc = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.soc.connect((self.host, PORT))
            self.root.after(0, lambda: self.label_status.config(
                text="Conectado ao servidor!", bg="#10b981"))

            buffer = ""
            while True:
                dados = self.soc.recv(1024)
                if not dados:
                    break
                buffer += dados.decode('utf-8')
                while "\n" in buffer:
                    linha, buffer = buffer.split("\n", 1)
                    if not linha.strip():
                        continue
                    pacote = protocolo.desempacotar_linha(linha)
                    if pacote:
                        self.root.after(0, self.processar_dados, pacote)

        except Exception as e:
            self.root.after(0, lambda: self.label_status.config(
                text="Erro de conexão.", bg="#ef4444"))
            self.root.after(0, lambda: messagebox.showerror(
                "Erro", f"Sem resposta do servidor: {e}"))

    # ── PROCESSAR PACOTES ─────────────────────────────────────────────────────
    def processar_dados(self, pacote):
        tipo = pacote.get("tipo")

        if tipo == "ID_JOGADOR":
            self.meu_id = pacote.get("id")
            cor = "#ef4444" if self.meu_id == 1 else "#3b82f6"
            self.label_identificacao.config(
                text=f"VOCÊ É O JOGADOR {self.meu_id}", fg=cor)

        elif tipo == "ESTADO":
            self.label_categoria.config(
                text=f"CATEGORIA: {pacote.get('categoria', '---')}")

            lista_estado = pacote.get("estado", [])
            partes = [c.upper() if c and c != "_" else "_" for c in lista_estado]
            self.label_palavra.config(text=" ".join(partes))

            ep1 = pacote.get("erros_p1", 0)
            ep2 = pacote.get("erros_p2", 0)
            self.label_erros_p1.config(text=f"Erros: {ep1}/6")
            self.label_erros_p2.config(text=f"Erros: {ep2}/6")
            self.txt_forca_p1.config(text=ESTADOS_FORCA[min(ep1, 6)])
            self.txt_forca_p2.config(text=ESTADOS_FORCA[min(ep2, 6)])

            if ep1 == 0 and ep2 == 0 and len(pacote.get("letras_usadas", [])) == 0:
                self.resetar_interface()

            if pacote.get("ultima_acao"):
                self.log(pacote.get("ultima_acao"))

            quem = pacote.get("quem_chutou")
            letra = pacote.get("letra_chutada")
            res = pacote.get("resultado_chute")

            if letra and letra in self.botoes_teclado:
                if res == "ACERTO":
                    cor_btn = "#bbf7d0"
                else:
                    cor_btn = "#fca5a5" if quem == 1 else "#bfdbfe"
                self.botoes_teclado[letra].config(state="disabled", bg=cor_btn)

        elif tipo == "FIM":
            for btn in self.botoes_teclado.values():
                btn.config(state="disabled")

            res = pacote.get("resultado")
            pal = pacote.get("palavra", "").upper()

            if "VITORIA_P" in res:
                vencedor = "1 (Vermelho)" if "P1" in res else "2 (Azul)"
                msg = f"Fim de jogo! O Jogador {vencedor} venceu!\nA palavra era: {pal}"
            else:
                msg = f"Ambos perderam na forca.\nA palavra era: {pal}"

            messagebox.showinfo("Fim da Rodada", msg)

    # ── AÇÕES ─────────────────────────────────────────────────────────────────
    def enviar_chute(self, letra):
        if self.soc:
            try:
                self.soc.sendall(protocolo.msg_chute(letra))
            except Exception:
                pass

    def votar_pular(self):
        if self.soc:
            try:
                self.soc.sendall(protocolo.msg_pular())
                self.btn_pular.config(state="disabled")
            except Exception:
                pass

    def resetar_interface(self):
        for btn in self.botoes_teclado.values():
            btn.config(state="normal", bg="#e5e7eb")
        self.btn_pular.config(state="normal")
        self.txt_log.config(state="normal")
        self.txt_log.delete("1.0", tk.END)
        self.txt_log.config(state="disabled")

    def desistir_e_sair(self):
        if messagebox.askyesno("Sair", "Tem certeza que deseja abandonar a arena?"):
            if self.soc:
                try:
                    self.soc.close()
                except Exception:
                    pass
            self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = EnforqICCliente(root)
    root.mainloop()
