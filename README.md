# 💱 Conversor de Moedas

Conversor de moedas via linha de comando que consome cotações em tempo real da API pública [Frankfurter](https://www.frankfurter.app/) — dados fornecidos pelo **Banco Central Europeu**, sem necessidade de chave de acesso.

![Python](https://img.shields.io/badge/python-3.10%2B-blue) ![status](https://img.shields.io/badge/status-concluído-brightgreen) ![license](https://img.shields.io/badge/licença-MIT-blue)

---

## Demonstração

```
$ python conversor.py 100 USD BRL EUR GBP

  100,00 USD  →  cotações de 2025-04-14

  ╭─────────────────────────────────────────────╮
  │ Moeda   Valor convertido   Taxa (1 USD)     │
  ├─────────────────────────────────────────────┤
  │ BRL        541,2300        5.412300         │
  │ EUR         91,8400        0.918400         │
  │ GBP         78,5200        0.785200         │
  ╰─────────────────────────────────────────────╯

  Fonte: Banco Central Europeu via api.frankfurter.app
```

---

## Instalação

```bash
# Clone o repositório
git clone https://github.com/seu-usuario/conversor-de-moedas.git
cd conversor-de-moedas

# Crie um ambiente virtual (recomendado)
python -m venv .venv
source .venv/bin/activate      # Linux/macOS
.venv\Scripts\activate         # Windows

# Instale as dependências
pip install -r requirements.txt
```

---

## Uso

### Modo interativo

```bash
python conversor.py
```

O programa solicita a moeda de origem, destino e valor de forma guiada.

### Conversão direta (argumentos)

```bash
# Uma moeda de destino
python conversor.py 100 USD BRL

# Várias moedas de destino de uma vez
python conversor.py 250 EUR BRL GBP JPY CHF
```

### Listar moedas disponíveis

```bash
# Todas as moedas
python conversor.py --moedas

# Filtrar por nome ou código
python conversor.py --moedas real
python conversor.py --moedas br
```

---

## Estrutura do Projeto

```
conversor-de-moedas/
├── conversor.py      # CLI interativo e modo direto
├── api.py            # Cliente da API Frankfurter
├── requirements.txt
└── README.md
```

---

## API utilizada

| Propriedade    | Detalhe                              |
|----------------|--------------------------------------|
| Nome           | Frankfurter                          |
| URL            | https://api.frankfurter.app          |
| Autenticação   | Nenhuma — gratuita e aberta          |
| Fonte dos dados| Banco Central Europeu (ECB)          |
| Atualização    | Dias úteis, ~16h CET                 |
| Moedas         | 33 moedas mundiais                   |

---

## Dependências

| Pacote    | Uso                              |
|-----------|----------------------------------|
| `requests`| Chamadas HTTP à API              |
| `rich`    | Interface de terminal estilizada |

---

## Licença

Distribuído sob a licença MIT.
