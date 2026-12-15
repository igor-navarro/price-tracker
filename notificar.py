import os

import requests
from dotenv import load_dotenv

load_dotenv()


def enviar(mensagem):
    topico = os.getenv("NTFY_TOPICO")
    if not topico:
        print("ntfy não configurado (.env).")
        return

    try:
        resp = requests.post(
            f"https://ntfy.sh/{topico}",
            data=mensagem.encode("utf-8"),
            headers={"Title": "Alerta de preco"},
            timeout=15,
        )
        resp.raise_for_status()
    except requests.RequestException:
        print("Não consegui enviar a notificação.")