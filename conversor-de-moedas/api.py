"""
Cliente para a API Frankfurter (https://api.frankfurter.app)
Dados fornecidos pelo Banco Central Europeu — sem chave de acesso necessária.
"""

import requests

BASE_URL = "https://api.frankfurter.app"
TIMEOUT = 10  # segundos


class APIError(Exception):
    """Erro de comunicação com a API."""


def _get(endpoint: str, params: dict = None) -> dict:
    try:
        resp = requests.get(f"{BASE_URL}{endpoint}", params=params, timeout=TIMEOUT)
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.ConnectionError:
        raise APIError("Sem conexão com a internet. Verifique sua rede.")
    except requests.exceptions.Timeout:
        raise APIError("A API demorou demais para responder. Tente novamente.")
    except requests.exceptions.HTTPError as e:
        raise APIError(f"Erro da API: {e.response.status_code} — {e.response.text}")


def listar_moedas() -> dict[str, str]:
    """Retorna dicionário {código: nome} de todas as moedas disponíveis."""
    return _get("/currencies")


def converter(valor: float, de: str, para: str) -> dict:
    """
    Converte um valor de uma moeda para outra.
    Retorna dict com 'amount', 'base', 'date', 'rates'.
    """
    data = _get("/latest", params={"amount": valor, "from": de.upper(), "to": para.upper()})
    return data


def converter_multiplos(valor: float, de: str, destinos: list[str]) -> dict:
    """Converte um valor para várias moedas de uma só vez."""
    alvos = ",".join(d.upper() for d in destinos)
    data = _get("/latest", params={"amount": valor, "from": de.upper(), "to": alvos})
    return data


def taxa_atual(de: str, para: str) -> float:
    """Retorna somente a taxa de câmbio entre duas moedas."""
    data = converter(1, de, para)
    return data["rates"][para.upper()]
