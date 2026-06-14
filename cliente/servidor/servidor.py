import socket
import threading
import json
import protocolo
from partida import Partida

HOST = '0.0.0.0' 
PORT = 50000

players = []
ids_disponiveis = [1, 2]
jogo_atual = Partida() 
lock_jogo = threading.Lock() 

erros_jogadores = {1: 0, 2: 0}
letras_tentadas = []
votos_pular = set()
partida_encerrada = False  

def BroadCast(pacote):
    for jogador_conn in list(players):
        try:
            jogador_conn.sendall(pacote)
        except Exception:
            pass

def resetar_partida_competitiva():
    global jogo_atual, erros_jogadores, letras_tentadas, partida_encerrada
    jogo_atual = Partida()
    erros_jogadores = {1: 0, 2: 0}
    letras_tentadas = []
    votos_pular.clear()
    partida_encerrada = False
    print("Nova partida competitiva iniciada com sucesso!")
    
    msg_resposta = {
        "tipo": "ESTADO",
        "categoria": jogo_atual.categoria.upper(),
        "estado": jogo_atual.estado,
        "erros_p1": 0,
        "erros_p2": 0,
        "letras_usadas": [],
        "ultima_acao": "--- Nova rodada iniciada! ---",
        "resultado_chute": None,
        "quem_chutou": None,
        "letra_chutada": None
    }
    BroadCast((json.dumps(msg_resposta) + "\n").encode('utf-8'))


def handle_client(conn, addr, player_id):
    global jogo_atual, partida_encerrada
    print(f"Jogador {player_id} conectado pelo IP: {addr}")
    
    # Envia o ID exclusivo para o cliente saber quem ele é
    msg_id = {"tipo": "ID_JOGADOR", "id": player_id}
    conn.sendall((json.dumps(msg_id) + "\n").encode('utf-8'))
    
    with lock_jogo:
        # CENÁRIO A: Você é o primeiro a entrar na sala
        if player_id == 1:
            msg_inicial = {
                "tipo": "ESTADO",
                "categoria": jogo_atual.categoria.upper(),
                "estado": jogo_atual.estado,
                "erros_p1": erros_jogadores[1],
                "erros_p2": erros_jogadores[2],
                "letras_usadas": letras_tentadas,
                "ultima_acao": "Você entrou na arena. Aguardando o Jogador 2..."
            }
            conn.sendall((json.dumps(msg_inicial) + "\n").encode('utf-8'))
            
        # CENÁRIO B: Você é o segundo a entrar (o jogo vai começar de verdade)
        elif player_id == 2:
            # Mensagem enviada exclusivamente para o Jogador 2 que acabou de chegar
            msg_p2 = {
                "tipo": "ESTADO",
                "categoria": jogo_atual.categoria.upper(),
                "estado": jogo_atual.estado,
                "erros_p1": erros_jogadores[1],
                "erros_p2": erros_jogadores[2],
                "letras_usadas": letras_tentadas,
                "ultima_acao": "O Jogador 1 estava te esperando na arena! Partida iniciada."
            }
            conn.sendall((json.dumps(msg_p2) + "\n").encode('utf-8'))
            
            # Mensagem enviada para o Jogador 1 que já estava na sala mofando esperando
            msg_p1 = {
                "tipo": "ESTADO",
                "categoria": jogo_atual.categoria.upper(),
                "estado": jogo_atual.estado,
                "erros_p1": erros_jogadores[1],
                "erros_p2": erros_jogadores[2],
                "letras_usadas": letras_tentadas,
                "ultima_acao": "O Jogador 2 entrou na arena! A rodada começou."
            }
            # Envia diretamente para a conexão do Jogador 1 (primeiro elemento da lista)
            if len(players) > 0:
                try:
                    players[0].sendall((json.dumps(msg_p1) + "\n").encode('utf-8'))
                except Exception:
                    pass
    
    while True:
        try:
            data = conn.recv(1024)
            if not data:
                break
                
            dicionario = protocolo.desempacotar_mensagem(data)
            if dicionario and dicionario.get("comando") == "CHUTAR":
                letra = dicionario.get("letra").lower()
                
                with lock_jogo:
                    if partida_encerrada:
                        continue
                        
                    if letra in letras_tentadas:
                        continue
                        
                    letras_tentadas.append(letra)
                    
                    if letra in jogo_atual.palavra:
                        for i in range(len(jogo_atual.palavra)):
                            if jogo_atual.palavra[i] == letra:
                                jogo_atual.estado[i] = letra
                        resultado_chute = "ACERTO"
                        acao_texto = f"P{player_id} ACERTOU '{letra.upper()}'"
                    else:
                        erros_jogadores[player_id] += 1
                        resultado_chute = "ERRO"
                        acao_texto = f"P{player_id} ERROU '{letra.upper()}'"
                    
                    ganhou = "_" not in jogo_atual.estado
                    p1_perdeu = erros_jogadores[1] >= 6
                    p2_perdeu = erros_jogadores[2] >= 6
                    
                    msg_atualizacao = {
                        "tipo": "ESTADO",
                        "categoria": jogo_atual.categoria.upper(),
                        "estado": jogo_atual.estado,
                        "erros_p1": erros_jogadores[1],
                        "erros_p2": erros_jogadores[2],
                        "letras_usadas": letras_tentadas,
                        "ultima_acao": acao_texto,
                        "resultado_chute": resultado_chute,
                        "quem_chutou": player_id,
                        "letra_chutada": letra
                    }
                    BroadCast((json.dumps(msg_atualizacao) + "\n").encode('utf-8'))
                    
                    if ganhou or p1_perdeu or p2_perdeu:
                        partida_encerrada = True 
                        
                        if ganhou:
                            resultado_fim = f"VITORIA_P{player_id}"
                        elif p1_perdeu and p2_perdeu:
                            resultado_fim = "EMPATE_DERROTA"
                        elif p1_perdeu:
                            resultado_fim = "VITORIA_P2_POR_W"
                        else:
                            resultado_fim = "VITORIA_P1_POR_W"
                            
                        msg_fim = {
                            "tipo": "FIM",
                            "resultado": resultado_fim,
                            "palavra": jogo_atual.palavra
                        }
                        BroadCast((json.dumps(msg_fim) + "\n").encode('utf-8'))
                        
                        # Executa o reset de forma síncrona e imediata no fluxo atual
                        resetar_partida_competitiva()

            elif dicionario and dicionario.get("comando") == "PULAR":
                with lock_jogo:
                    if partida_encerrada:
                        continue
                        
                    votos_pular.add(player_id)
                    
                    if len(votos_pular) == 2:
                        # Os dois concordaram, avisa e reseta o jogo
                        msg_atualizacao = {
                            "tipo": "ESTADO",
                            "categoria": jogo_atual.categoria.upper(),
                            "estado": jogo_atual.estado,
                            "erros_p1": erros_jogadores[1],
                            "erros_p2": erros_jogadores[2],
                            "letras_usadas": letras_tentadas,
                            "ultima_acao": "Os dois concordaram! Sorteando nova palavra..."
                        }
                        BroadCast((json.dumps(msg_atualizacao) + "\n").encode('utf-8'))
                        resetar_partida_competitiva()
                    else:
                        # Apenas um votou por enquanto
                        msg_atualizacao = {
                            "tipo": "ESTADO",
                            "categoria": jogo_atual.categoria.upper(),
                            "estado": jogo_atual.estado,
                            "erros_p1": erros_jogadores[1],
                            "erros_p2": erros_jogadores[2],
                            "letras_usadas": letras_tentadas,
                            "ultima_acao": f"Jogador {player_id} votou para trocar a palavra (1/2)."
                        }
                        BroadCast((json.dumps(msg_atualizacao) + "\n").encode('utf-8'))
                    
        except (ConnectionResetError, ConnectionAbortedError):
            break 
            
    print(f"Jogador {player_id} ({addr}) desconectou.")
    if conn in players:
        players.remove(conn)
        
    if player_id not in ids_disponiveis:
        ids_disponiveis.append(player_id)
        ids_disponiveis.sort()
        
    conn.close()

    msg_desconexao = {
        "tipo": "ESTADO",
        "categoria": jogo_atual.categoria.upper(),
        "estado": jogo_atual.estado,
        "erros_p1": erros_jogadores[1],
        "erros_p2": erros_jogadores[2],
        "letras_usadas": letras_tentadas,
        "ultima_acao": f"🚨 O Jogador {player_id} abandonou/saiu da arena!"
    }
    BroadCast((json.dumps(msg_desconexao) + "\n").encode('utf-8'))

def start_server():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s_server:
        s_server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s_server.bind((HOST, PORT))
        s_server.listen(2)
        print(f"Servidor Competitivo Corrigido na porta {PORT}...")

        while True:
            try:
                conn, addr = s_server.accept()
                
                if len(players) >= 2 or len(ids_disponiveis) == 0:
                    conn.close()
                    continue
                    
                player_id = ids_disponiveis.pop(0)
                
                players.append(conn)
                thread = threading.Thread(target=handle_client, args=(conn, addr, player_id))
                thread.start()
            except Exception:
                pass

if __name__ == "__main__":
    start_server()