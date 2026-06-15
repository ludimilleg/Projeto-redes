import socket
import threading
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


def broadcast(pacote):
    for conn in list(players):
        try:
            conn.sendall(pacote)
        except Exception:
            pass


def resetar_partida():
    global jogo_atual, erros_jogadores, letras_tentadas, partida_encerrada
    jogo_atual = Partida()
    erros_jogadores = {1: 0, 2: 0}
    letras_tentadas = []
    votos_pular.clear()
    partida_encerrada = False
    print("Nova partida iniciada.")

    broadcast(protocolo.msg_estado(
        categoria=jogo_atual.categoria.upper(),
        estado=jogo_atual.estado,
        erros_p1=0,
        erros_p2=0,
        letras_usadas=[],
        ultima_acao="--- Nova rodada iniciada! ---"
    ))


def handle_client(conn, addr, player_id):
    global partida_encerrada

    print(f"Jogador {player_id} conectado: {addr}")

    # Envia ID
    conn.sendall(protocolo.msg_id_jogador(player_id))

    # Envia estado inicial
    with lock_jogo:
        if player_id == 1:
            acao = "Você entrou na arena. Aguardando o Jogador 2..."
            conn.sendall(protocolo.msg_estado(
                jogo_atual.categoria.upper(), jogo_atual.estado,
                erros_jogadores[1], erros_jogadores[2],
                letras_tentadas, acao
            ))
        else:
            # Avisa P2
            conn.sendall(protocolo.msg_estado(
                jogo_atual.categoria.upper(), jogo_atual.estado,
                erros_jogadores[1], erros_jogadores[2],
                letras_tentadas, "O Jogador 1 estava te esperando! Partida iniciada."
            ))
            # Avisa P1
            if players:
                try:
                    players[0].sendall(protocolo.msg_estado(
                        jogo_atual.categoria.upper(), jogo_atual.estado,
                        erros_jogadores[1], erros_jogadores[2],
                        letras_tentadas, "O Jogador 2 entrou na arena! A rodada começou."
                    ))
                except Exception:
                    pass

    # Loop principal
    buffer = ""
    while True:
        try:
            dados = conn.recv(1024)
            if not dados:
                break

            buffer += dados.decode('utf-8')
            while "\n" in buffer:
                linha, buffer = buffer.split("\n", 1)
                if not linha.strip():
                    continue

                dicionario = protocolo.desempacotar_linha(linha)
                if not dicionario:
                    continue

                comando = dicionario.get("comando")

                with lock_jogo:
                    if partida_encerrada:
                        continue

                    if comando == "CHUTAR":
                        letra = dicionario.get("letra", "").lower()

                        if letra in letras_tentadas:
                            continue

                        letras_tentadas.append(letra)

                        if letra in jogo_atual.palavra:
                            for i, c in enumerate(jogo_atual.palavra):
                                if c == letra:
                                    jogo_atual.estado[i] = letra
                            resultado = "ACERTO"
                            acao = f"P{player_id} ACERTOU '{letra.upper()}'"
                        else:
                            erros_jogadores[player_id] += 1
                            resultado = "ERRO"
                            acao = f"P{player_id} ERROU '{letra.upper()}'"

                        broadcast(protocolo.msg_estado(
                            jogo_atual.categoria.upper(), jogo_atual.estado,
                            erros_jogadores[1], erros_jogadores[2],
                            letras_tentadas, acao,
                            resultado_chute=resultado,
                            quem_chutou=player_id,
                            letra_chutada=letra
                        ))

                        ganhou = "_" not in jogo_atual.estado
                        p1_perdeu = erros_jogadores[1] >= 6
                        p2_perdeu = erros_jogadores[2] >= 6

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

                            broadcast(protocolo.msg_fim(resultado_fim, jogo_atual.palavra))
                            resetar_partida()

                    elif comando == "PULAR":
                        votos_pular.add(player_id)

                        if len(votos_pular) == 2:
                            broadcast(protocolo.msg_estado(
                                jogo_atual.categoria.upper(), jogo_atual.estado,
                                erros_jogadores[1], erros_jogadores[2],
                                letras_tentadas, "Os dois concordaram! Sorteando nova palavra..."
                            ))
                            resetar_partida()
                        else:
                            broadcast(protocolo.msg_estado(
                                jogo_atual.categoria.upper(), jogo_atual.estado,
                                erros_jogadores[1], erros_jogadores[2],
                                letras_tentadas,
                                f"Jogador {player_id} votou para trocar a palavra (1/2)."
                            ))

        except (ConnectionResetError, ConnectionAbortedError):
            break

    print(f"Jogador {player_id} ({addr}) desconectou.")
    if conn in players:
        players.remove(conn)
    if player_id not in ids_disponiveis:
        ids_disponiveis.append(player_id)
        ids_disponiveis.sort()
    conn.close()

    broadcast(protocolo.msg_estado(
        jogo_atual.categoria.upper(), jogo_atual.estado,
        erros_jogadores[1], erros_jogadores[2],
        letras_tentadas, f"O Jogador {player_id} abandonou a arena!"
    ))


def start_server():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind((HOST, PORT))
        s.listen(2)
        print(f"Servidor na porta {PORT}...")

        while True:
            try:
                conn, addr = s.accept()
                if len(players) >= 2 or not ids_disponiveis:
                    conn.close()
                    continue
                player_id = ids_disponiveis.pop(0)
                players.append(conn)
                threading.Thread(target=handle_client, args=(conn, addr, player_id), daemon=True).start()
            except Exception:
                pass


if __name__ == "__main__":
    start_server()
