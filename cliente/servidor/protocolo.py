import json

# ── PRIMITIVAS DE REDE ────────────────────────────────────────────────────────

def empacotar_mensagem(dicionario):
    """Converte dict → bytes prontos para sendall."""
    return (json.dumps(dicionario) + "\n").encode('utf-8')

def desempacotar_mensagem(dados_bytes):
    """Converte bytes → dict. Retorna None se inválido."""
    if not dados_bytes:
        return None
    try:
        return json.loads(dados_bytes.decode('utf-8').strip())
    except (json.JSONDecodeError, UnicodeDecodeError):
        print(f"[PROTOCOLO] Mensagem mal formatada: {dados_bytes}")
        return None

def desempacotar_linha(linha_str):
    """Converte string já decodificada → dict (usada no buffer do cliente)."""
    try:
        return json.loads(linha_str.strip())
    except json.JSONDecodeError:
        print(f"[PROTOCOLO] Linha mal formatada: {linha_str}")
        return None

# ── MENSAGENS CLIENTE → SERVIDOR ─────────────────────────────────────────────

def msg_chute(letra):
    return empacotar_mensagem({"comando": "CHUTAR", "letra": letra.lower()})

def msg_pular():
    return empacotar_mensagem({"comando": "PULAR"})

# ── MENSAGENS SERVIDOR → CLIENTE ─────────────────────────────────────────────

def msg_id_jogador(player_id):
    return empacotar_mensagem({"tipo": "ID_JOGADOR", "id": player_id})

def msg_estado(categoria, estado, erros_p1, erros_p2, letras_usadas,
               ultima_acao, resultado_chute=None, quem_chutou=None, letra_chutada=None):
    return empacotar_mensagem({
        "tipo": "ESTADO",
        "categoria": categoria,
        "estado": estado,
        "erros_p1": erros_p1,
        "erros_p2": erros_p2,
        "letras_usadas": letras_usadas,
        "ultima_acao": ultima_acao,
        "resultado_chute": resultado_chute,
        "quem_chutou": quem_chutou,
        "letra_chutada": letra_chutada
    })

def msg_fim(resultado, palavra):
    return empacotar_mensagem({"tipo": "FIM", "resultado": resultado, "palavra": palavra})
