import json

def empacotar_mensagem(dicionario_dados):
    mensagem_texto = json.dumps(dicionario_dados)
    mensagem_bytes = (mensagem_texto + "\n").encode('utf-8')
    return mensagem_bytes

def desempacotar_mensagem(dados_bytes):
    if not dados_bytes:
        return None
        
    texto = dados_bytes.decode('utf-8').strip()
    
    try:
        dicionario = json.loads(texto)
        return dicionario
    except json.JSONDecodeError:
        print(f"Erro no protocolo: Mensagem mal formatada -> {texto}")
        return None

def criar_msg_chute(letra):
    return {
        "comando": "CHUTAR",
        "letra": letra
    }

def criar_msg_estado(partida):
    return {
        "tipo": "ESTADO",
        "categoria": partida.categoria,
        "estado": partida.estado,
        "erros": partida.erros,
        "letras_usadas": partida.letras_usadas 
    }

def criar_msg_fim(resultado, palavra_correta):
    return {
        "tipo": "FIM",
        "resultado": resultado,
        "palavra": palavra_correta
    }

def processar_comando_cliente(mensagem_recebida_bytes, partida):
    dicionario = desempacotar_mensagem(mensagem_recebida_bytes)
    
    if dicionario is None:
        return None
        
    comando = dicionario.get("comando")
    
    if comando == "CHUTAR":
        letra = dicionario.get("letra")
        
        partida.tentar_letra(letra)
        
        msg_resposta = criar_msg_estado(partida)
        return empacotar_mensagem(msg_resposta)
        
    return None