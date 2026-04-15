"""
Conversor de Moedas — CLI interativo com cotações em tempo real.

Uso:
  python conversor.py                        # modo interativo
  python conversor.py 100 USD BRL            # conversão direta
  python conversor.py 100 USD BRL EUR GBP    # para múltiplas moedas
  python conversor.py --moedas               # listar moedas disponíveis
  python conversor.py --moedas br            # filtrar por termo
"""

import sys
import argparse

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt
from rich.text import Text
from rich import box
from rich.columns import Columns
from rich.padding import Padding

import api
from api import APIError

console = Console()

MOEDAS_COMUNS = ["USD", "EUR", "BRL", "GBP", "JPY", "CAD", "AUD", "CHF", "CNY", "ARS"]


# ──────────────────────────────────────────────
# Helpers de exibição
# ──────────────────────────────────────────────

def exibir_resultado(valor: float, de: str, data: dict) -> None:
    de = de.upper()
    rates = data["rates"]
    data_cotacao = data.get("date", "—")

    table = Table(
        box=box.ROUNDED,
        border_style="bright_blue",
        show_header=True,
        header_style="bold bright_white",
        title=f"[bold cyan]{valor:,.2f} {de}[/bold cyan]  →  cotações de [dim]{data_cotacao}[/dim]",
        title_style="bold",
        min_width=44,
    )
    table.add_column("Moeda", style="bold yellow", no_wrap=True)
    table.add_column("Valor convertido", style="bold green", justify="right")
    table.add_column("Taxa (1 {})".format(de), style="dim", justify="right")

    for codigo, total in sorted(rates.items()):
        taxa = total / valor if valor else 0
        table.add_row(codigo, f"{total:>14,.4f}", f"{taxa:.6f}")

    console.print()
    console.print(table)
    console.print(
        f"  [dim]Fonte: Banco Central Europeu via api.frankfurter.app[/dim]\n"
    )


def exibir_moedas(filtro: str = "") -> None:
    try:
        moedas = api.listar_moedas()
    except APIError as e:
        console.print(f"[bold red]Erro:[/bold red] {e}")
        return

    if filtro:
        filtro = filtro.lower()
        moedas = {k: v for k, v in moedas.items() if filtro in k.lower() or filtro in v.lower()}

    table = Table(
        box=box.SIMPLE_HEAD,
        border_style="bright_blue",
        header_style="bold bright_white",
        title=f"[bold cyan]Moedas disponíveis[/bold cyan]"
              + (f"  [dim](filtro: '{filtro}')[/dim]" if filtro else ""),
        min_width=40,
    )
    table.add_column("Código", style="bold yellow", width=8)
    table.add_column("Nome", style="white")

    for codigo, nome in sorted(moedas.items()):
        table.add_row(codigo, nome)

    console.print()
    console.print(table)
    console.print(f"  [dim]{len(moedas)} moedas encontradas.[/dim]\n")


# ──────────────────────────────────────────────
# Modo interativo
# ──────────────────────────────────────────────

def modo_interativo() -> None:
    console.print(Panel.fit(
        "[bold cyan]Conversor de Moedas[/bold cyan]  [dim]— cotações em tempo real[/dim]\n"
        "[dim]Fonte: Banco Central Europeu  •  api.frankfurter.app[/dim]",
        border_style="bright_blue",
        padding=(0, 2),
    ))

    # Sugestão de moedas comuns
    sugestoes = Text()
    for i, m in enumerate(MOEDAS_COMUNS):
        sugestoes.append(m, style="bold yellow")
        if i < len(MOEDAS_COMUNS) - 1:
            sugestoes.append("  ")
    console.print(Padding(Text.assemble(("[dim]Moedas comuns:[/dim] "), sugestoes), (0, 1)))
    console.print()

    try:
        moedas_disponiveis = set(api.listar_moedas().keys())
    except APIError as e:
        console.print(f"[bold red]Erro ao carregar moedas:[/bold red] {e}")
        sys.exit(1)

    while True:
        try:
            # Moeda de origem
            de = Prompt.ask("[bold]Moeda de origem [/bold][dim](ex: USD)[/dim]").strip().upper()
            if de not in moedas_disponiveis:
                console.print(f"  [red]'{de}' não encontrada. Use --moedas para ver a lista.[/red]\n")
                continue

            # Moeda(s) de destino
            para_input = Prompt.ask(
                "[bold]Moeda(s) de destino[/bold] [dim](ex: BRL  ou  BRL EUR GBP)[/dim]"
            ).strip().upper()
            destinos = [m for m in para_input.split() if m]

            invalidas = [m for m in destinos if m not in moedas_disponiveis and m != de]
            if invalidas:
                console.print(f"  [red]Não reconhecidas: {', '.join(invalidas)}[/red]\n")
                continue
            if not destinos:
                console.print("  [red]Informe ao menos uma moeda de destino.[/red]\n")
                continue

            # Valor
            valor_str = Prompt.ask("[bold]Valor a converter[/bold]").strip().replace(",", ".")
            valor = float(valor_str)
            if valor <= 0:
                raise ValueError

        except ValueError:
            console.print("  [red]Valor inválido. Digite um número positivo.[/red]\n")
            continue
        except (KeyboardInterrupt, EOFError):
            console.print("\n[dim]Até logo![/dim]")
            break

        # Chamada à API
        try:
            with console.status("[bold cyan]Buscando cotações...[/bold cyan]"):
                if len(destinos) == 1:
                    data = api.converter(valor, de, destinos[0])
                else:
                    data = api.converter_multiplos(valor, de, destinos)
        except APIError as e:
            console.print(f"\n[bold red]Erro:[/bold red] {e}\n")
            continue

        exibir_resultado(valor, de, data)

        continuar = Prompt.ask(
            "[dim]Nova conversão?[/dim]", choices=["s", "n"], default="s"
        )
        if continuar == "n":
            console.print("[dim]Até logo![/dim]\n")
            break
        console.print()


# ──────────────────────────────────────────────
# Modo linha de comando direto
# ──────────────────────────────────────────────

def modo_direto(valor: float, de: str, destinos: list[str]) -> None:
    try:
        with console.status("[bold cyan]Buscando cotações...[/bold cyan]"):
            if len(destinos) == 1:
                data = api.converter(valor, de, destinos[0])
            else:
                data = api.converter_multiplos(valor, de, destinos)
    except APIError as e:
        console.print(f"[bold red]Erro:[/bold red] {e}")
        sys.exit(1)

    exibir_resultado(valor, de, data)


# ──────────────────────────────────────────────
# Entry point
# ──────────────────────────────────────────────

def main() -> None:
    parser = argparse.ArgumentParser(
        prog="conversor",
        description="Conversor de moedas com cotações em tempo real.",
        add_help=True,
    )
    parser.add_argument(
        "args",
        nargs="*",
        metavar="VALOR DE PARA",
        help="Ex: 100 USD BRL  ou  100 USD BRL EUR GBP",
    )
    parser.add_argument(
        "--moedas",
        nargs="?",
        const="",
        metavar="FILTRO",
        help="Lista as moedas disponíveis. Aceita filtro opcional (ex: --moedas real).",
    )

    opts = parser.parse_args()

    if opts.moedas is not None:
        exibir_moedas(opts.moedas)
        return

    if opts.args:
        if len(opts.args) < 3:
            console.print("[red]Uso:[/red] python conversor.py <valor> <DE> <PARA> [PARA2 ...]")
            sys.exit(1)
        try:
            valor = float(opts.args[0].replace(",", "."))
        except ValueError:
            console.print(f"[red]Valor inválido:[/red] '{opts.args[0]}'")
            sys.exit(1)
        de = opts.args[1].upper()
        destinos = [m.upper() for m in opts.args[2:]]
        modo_direto(valor, de, destinos)
        return

    modo_interativo()


if __name__ == "__main__":
    main()
