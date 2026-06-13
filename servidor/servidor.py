import socket
import threading
import protocolo
from partida import Partida

HOST = '0.0.0.0' 
PORT = 50000

players = []
jogo_atual = Partida() 

def handle_client(conn, addr, player_id):
    print(f"Jogador {player_id} conectado pelo IP: {addr}")
    msg_inicial = protocolo.criar_msg_estado(jogo_atual)
    conn.sendall(protocolo.empacotar_mensagem(msg_inicial))
    while True:
        try:
            data = conn.recv(1024)
            if not data:
                break
            dicionario = protocolo.desempacotar_mensagem(data)
            if dicionario and dicionario.get("comando") == "CHUTAR":
                letra = dicionario.get("letra")
                jogo_atual.tentar_letra(letra)
                print(f"Jogador {player_id} chutou a letra: {letra}")
                msg_resposta = protocolo.criar_msg_estado(jogo_atual)
                pacote = protocolo.empacotar_mensagem(msg_resposta)
                for jogador_conn in players:
                    jogador_conn.sendall(pacote)
        except ConnectionResetError:
            break     
    print(f"Jogador {player_id} ({addr}) desconectou.")
    if conn in players:
        players.remove(conn)
    conn.close()

def start_server():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s_server:
        s_server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s_server.bind((HOST, PORT))
        s_server.listen(2)
        print(f"Servidor escutando na porta {PORT}...")
        print(f"Compartilhe o IP local da máquina com o outro jogador.")

        player_count = 1
        while len(players) < 2:
            conn, addr = s_server.accept()
            players.append(conn)
            
            thread = threading.Thread(target=handle_client, args=(conn, addr, player_count))
            thread.start()
            player_count += 1
            
        print("Players conectados. Bem-vindos ao InforqIC!")

if __name__ == "__main__":
    start_server()