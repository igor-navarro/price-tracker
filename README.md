# Price Tracker

Comparador e rastreador de preços em Python. Você informa os links de um produto em várias lojas e o programa lê o preço de cada uma, destaca o menor, guarda o histórico em um banco SQLite e avisa no celular quando o preço cai abaixo do valor que você definiu.

## Sumário

- [Funcionalidades](#funcionalidades)
- [Como funciona](#como-funciona)
- [Lojas suportadas](#lojas-suportadas)
- [Estrutura do projeto](#estrutura-do-projeto)
- [Instalação](#instalação)
- [Configuração](#configuração)
- [Uso](#uso)
- [Execução automática](#execução-automática-windows)
- [Testes e CI](#testes-e-ci)
- [Decisões de projeto](#decisões-de-projeto)
- [Limitações conhecidas](#limitações-conhecidas)
- [Próximos passos](#próximos-passos)
- [Tecnologias](#tecnologias)

## Funcionalidades

- **Comparação entre lojas:** lê o preço de cada link e destaca o menor
- **Histórico de preços:** cada consulta é salva em SQLite, com data, loja e valor
- **Alerta no celular:** notificação via [ntfy](https://ntfy.sh) quando o menor preço fica abaixo do alvo
- **Interface gráfica:** janela em Tkinter com tabela, destaque do menor preço e abertura do produto com duplo clique
- **Resiliência:** tenta de novo (até 3 vezes) em falhas temporárias e continua com as outras lojas quando uma falha
- **Configuração simples:** produtos, links e preços-alvo ficam em um único arquivo JSON
- **Execução automática:** script para agendar a verificação no Windows
- **Testes automatizados:** rodam localmente e a cada `push` no GitHub Actions

## Como funciona

```mermaid
flowchart LR
    A[produtos.json] --> B[comparar.py / janela.py]
    B --> C[lojas/jsonld.py]
    C -->|HTTP + JSON-LD| D[(Páginas das lojas)]
    C --> B
    B --> E[(historico.db)]
    B --> F{Menor preço<br/>abaixo do alvo?}
    F -->|sim| G[notificar.py]
    G --> H[Celular via ntfy]
```

A maioria das lojas publica os dados do produto em um bloco `<script type="application/ld+json">` (o formato que o Google usa para exibir preços nos resultados de busca). O programa:

1. Baixa a página do produto com um `User-Agent` de navegador
2. Procura no HTML os blocos JSON-LD e localiza o objeto do tipo `Product`
3. Lê o preço em `offers.price` (ou `offers.lowPrice`) e converte formatos como `1.299,90`
4. Repete para cada loja, compara e grava no histórico

Ler o JSON-LD é mais estável do que procurar o preço por classe CSS, porque o formato é padronizado e muda menos que o layout do site.

## Lojas suportadas

| Loja | Situação | Observação |
|---|---|---|
| Kabum | Funciona | Lê o preço pelo JSON-LD |
| Terabyte | Funciona | Pode bloquear (403) em alguns momentos |
| Pichau | Bloqueia | Responde 403 a requisições automáticas |
| Mercado Livre | Bloqueia | Redireciona para uma página de verificação |

Qualquer loja que publique o JSON-LD do produto tende a funcionar sem código novo: basta colocar o link no `produtos.json`.

## Estrutura do projeto

```
price-tracker/
├── lojas/
│   ├── __init__.py
│   └── jsonld.py          # download da página e extração do preço
├── .github/workflows/
│   └── tests.yml          # CI: roda o pytest a cada push
├── comparar.py            # execução no terminal
├── janela.py              # interface gráfica (Tkinter)
├── historico.py           # gravação e consulta do SQLite
├── ver_historico.py       # mostra o histórico de um produto
├── notificar.py           # envio de alertas (ntfy)
├── produtos.json          # produtos, links e preços-alvo
├── rodar.bat              # usado pelo Agendador de Tarefas
├── test_jsonld.py         # testes da leitura de preço
├── test_historico.py      # testes do histórico
├── requirements.txt
└── .env.example           # modelo das variáveis de ambiente
```

## Instalação

Requisitos: Python 3.13+ e Git.

```bash
git clone https://github.com/igor-navarro/price-tracker.git
cd price-tracker
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

No PowerShell, se a ativação do ambiente virtual for bloqueada:

```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

## Configuração

### Produtos

Edite o `produtos.json` com o nome do produto, o preço-alvo e os links de cada loja:

```json
{
  "Mouse Attack Shark X11": {
    "alvo": 150.00,
    "links": [
      "https://www.kabum.com.br/produto/...",
      "https://www.terabyteshop.com.br/produto/..."
    ]
  }
}
```

Use sempre a página do **produto**, não uma página de busca ou de listagem. Para acompanhar outro item, basta adicionar uma nova entrada.

### Alertas no celular (opcional)

1. Instale o app **ntfy** no celular e assine um tópico com um nome longo e difícil de adivinhar
2. Copie o modelo e preencha:

```bash
copy .env.example .env
```

```
NTFY_TOPICO=seu_topico_aqui
```

O nome do tópico funciona como uma senha: quem o souber consegue ler suas notificações. O `.env` está no `.gitignore` e **nunca** deve ser enviado ao GitHub.

## Uso

```bash
python comparar.py       # consulta no terminal
python janela.py         # interface gráfica
python ver_historico.py  # histórico de preços de um produto
```

Na interface gráfica, clique em **Consultar preços**. A linha mais barata de cada produto fica destacada em verde, e um duplo clique em qualquer linha abre a página da loja.

Exemplo de saída no terminal:

```
=== Mouse Attack Shark X11 ===
Kabum: R$ 149.99
Terabyteshop: bloqueou o acesso (403)

Menor preço: R$ 149.99 na Kabum

ALERTA: abaixo do alvo de R$ 150.00!
```

## Execução automática (Windows)

O `rodar.bat` ativa o ambiente virtual, executa o `comparar.py` e acrescenta a saída ao `log.txt`. Para agendar a cada 6 horas pelo Agendador de Tarefas:

```bash
schtasks /create /tn "PriceTracker" /tr "CAMINHO\DO\PROJETO\rodar.bat" /sc hourly /mo 6
```

Para executar na hora ou remover a tarefa:

```bash
schtasks /run /tn "PriceTracker"
schtasks /delete /tn "PriceTracker" /f
```

O computador precisa estar ligado no horário da tarefa. Se o preço continuar abaixo do alvo, o alerta é enviado a cada execução.

## Testes e CI

```bash
python -m pytest
```

Os testes cobrem a conversão de preços (formato brasileiro, vírgula, ponto), a busca do objeto `Product` em diferentes estruturas de JSON-LD (lista, `@graph`, tipo múltiplo) e a gravação e consulta do histórico, com um banco temporário que não toca no `historico.db` real.

O workflow em `.github/workflows/tests.yml` roda a suíte automaticamente a cada `push` na branch `main`.

## Decisões de projeto

- **JSON-LD em vez de seletores CSS:** formato padronizado, mais estável a mudanças de layout
- **Um módulo por responsabilidade:** coleta (`lojas/`), persistência (`historico.py`), alerta (`notificar.py`) e interfaces (`comparar.py`, `janela.py`) são independentes
- **Configuração fora do código:** produtos e alvos no JSON, segredos no `.env`
- **Falha isolada por loja:** um erro em uma loja não interrompe a consulta das outras
- **Tentativas com espera crescente:** reduz falhas passageiras sem sobrecarregar os sites
- **Thread na interface:** a janela não trava enquanto as lojas respondem

## Limitações conhecidas

- Algumas lojas bloqueiam requisições automáticas (403, captcha ou verificação), e o programa só registra o bloqueio
- Lojas que não publicam JSON-LD com preço não são lidas
- O preço lido é o que a loja declara no JSON-LD e pode diferir do valor à vista ou parcelado mostrado na página
- O agendamento depende do computador estar ligado
- Respeite os termos de uso de cada loja e mantenha a frequência baixa

## Próximos passos

- [ ] Gráfico do histórico de preços na interface
- [ ] Aviso apenas quando o preço mudar, para evitar alertas repetidos
- [ ] Suporte a lojas com bloqueio, usando um navegador automatizado (Playwright)
- [ ] Mercado Livre pela API oficial
- [ ] Execução na nuvem (GitHub Actions agendado)

## Tecnologias

Python · requests · BeautifulSoup · SQLite · Tkinter · python-dotenv · pytest · GitHub Actions · ntfy