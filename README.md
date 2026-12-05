# Price Tracker

Comparador de preços em Python: lê o preço de páginas de produto (via JSON-LD) em várias lojas e mostra o menor.

![Testes](https://github.com/igor-navarro/price-tracker/actions/workflows/tests.yml/badge.svg)

## Lojas testadas
- Kabum: funciona
- Terabyte: funciona
- Pichau e Mercado Livre: bloqueiam requisições automáticas

## Como usar
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python comparar.py
```

Edite a lista `PRODUTOS` no `comparar.py` com os links dos produtos.

## Histórico de preços
Cada consulta é salva em um banco SQLite local (`historico.db`).
Para ver o histórico de um produto:
```bash
python ver_historico.py
```
## Configuração dos produtos
Os produtos ficam no `produtos.json`: nome, preço-alvo e os links de cada loja.
Quando o menor preço fica abaixo do alvo, o programa mostra um alerta.

## Como configurar os produtos
Edite o `produtos.json` com o nome do produto, o preço-alvo e os links de cada loja:
```json
{
  "Meu produto": {
    "alvo": 150.00,
    "links": ["https://loja1.com/produto", "https://loja2.com/produto"]
  }
}
```

## Alerta no Telegram (opcional)
1. Crie um bot com o @BotFather e pegue o token.
2. Copie `.env.example` para `.env` e preencha o token e o chat id.
3. Nunca suba o `.env` para o GitHub.

## Instalação
```bash
git clone https://github.com/igor-navarro/price-tracker.git
cd price-tracker
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```
Depois copie `.env.example` para `.env` (opcional, só para o alerta no Telegram) e rode:
```bash
python comparar.py
```