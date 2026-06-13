import socket
import threading
import sys
import protocolo

#teste em máquinas diferentes na mesma rede trocar pelo IP local da máquina
HOST = '127.0.0.1' 
PORT = 50000

def receber_mensagens(s_client):
    while True:
        try:
            data = s_client.recv(1024)
            if not data:
                print("\nConexão com o servidor perdida.")
                break
            
            dicionario = protocolo.desempacotar_mensagem(data)
            
            if dicionario and dicionario.get("tipo") == "ESTADO":
                estado_atual = " ".join(dicionario.get("estado"))
                erros = dicionario.get("erros")
                letras_usadas = dicionario.get("letras_usadas")
                
                print("\n" + "="*40)
                print(f"Categoria: {dicionario.get('categoria').capitalize()}")
                print(f"Palavra:   {estado_atual}")
                print(f"Erros:     {erros}/6")
                print(f"Letras:    {', '.join(letras_usadas) if letras_usadas else 'Nenhuma'}")
                print("="*40)
                
                if "_" not in dicionario.get("estado"):
                    print("\nVitória!")
                    break
                elif erros >= 6:
                    print("\nFim de jogo! Limite de erros atingido.")
                    break
                print("\nSua vez! Digite uma letra: ", end="", flush=True)

        except ConnectionResetError:
            print("\nServidor encerrou a conexão inesperadamente.")
            break
        except Exception as e:
            print(f"\nErro na rede: {e}")
            break
            
    s_client.close()
    import os
    os._exit(0)

def start_client():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s_client:
        try:
            s_client.connect((HOST, PORT))
            print(f"Conectado ao servidor!")
            print("Aguardando o estado inicial ou o outro jogador...")         
            thread_receber = threading.Thread(target=receber_mensagens, args=(s_client,))
            thread_receber.daemon = True 
            thread_receber.start()

            while True:
                letra = input()
                if len(letra) != 1 or not letra.isalpha():
                    print("Por favor, digite apenas UMA letra válida: ", end="", flush=True)
                    continue
                msg_chute = protocolo.criar_msg_chute(letra.lower())
                pacote = protocolo.empacotar_mensagem(msg_chute)
                s_client.sendall(pacote)
                
        except ConnectionRefusedError:
            print(f"Não foi possível conectar em {HOST}:{PORT}. O servidor está rodando?")
        except KeyboardInterrupt:
            print("\nSaindo do jogo...")

if __name__ == "__main__":
    start_client()