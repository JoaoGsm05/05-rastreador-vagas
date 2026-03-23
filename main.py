"""
main.py - Rastreador de Vagas de Emprego
Ponto de entrada com menu interativo no terminal

Uso:
    python main.py
    python main.py --listar
    python main.py --adicionar
    python main.py --status "Empresa" "Entrevista"
"""

import argparse
from datetime import datetime
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.prompt import Prompt, Confirm

from tracker import RastreadorVagas
from config import config

console = Console()


def exibir_banner() -> None:
    """Exibe o banner da aplicação."""
    banner = Text()
    banner.append("  💼  RASTREADOR DE VAGAS  💼\n\n", style="bold white")
    banner.append("  Organize sua busca de emprego\n", style="cyan")

    modo = "Notion 🔗" if config.notion_configurado() else "Local 💾"
    banner.append(f"  Modo: {modo}\n", style="dim")

    console.print(Panel(banner, border_style="blue", padding=(1, 4)))


def menu_adicionar_vaga(rastreador: RastreadorVagas) -> None:
    """Interação para adicionar uma nova vaga."""
    console.print("\n[bold cyan]➕ Adicionar Nova Vaga[/bold cyan]\n")

    empresa = Prompt.ask("[bold]Empresa[/bold]").strip()
    if not empresa:
        console.print("[red]Nome da empresa é obrigatório![/red]")
        return

    cargo = Prompt.ask("[bold]Cargo/Posição[/bold]").strip()
    if not cargo:
        console.print("[red]Cargo é obrigatório![/red]")
        return

    # Escolhe o status
    console.print("\n[bold]Status:[/bold]")
    for i, status in enumerate(config.STATUS_VALIDOS, 1):
        emoji = config.STATUS_EMOJIS.get(status, "")
        cor = config.STATUS_CORES.get(status, "white")
        console.print(f"  [{cor}]{i}. {emoji} {status}[/{cor}]")

    opcao_status = Prompt.ask(
        "Escolha o status",
        choices=[str(i) for i in range(1, len(config.STATUS_VALIDOS) + 1)],
        default="1"
    )
    status = config.STATUS_VALIDOS[int(opcao_status) - 1]

    # Data de candidatura
    data_hoje = datetime.now().strftime("%Y-%m-%d")
    data_input = Prompt.ask(
        f"[bold]Data de candidatura[/bold] (YYYY-MM-DD)",
        default=data_hoje
    ).strip()

    # Salário
    salario = Prompt.ask(
        "[bold]Faixa salarial[/bold] [dim](opcional, ex: R$ 5.000 - R$ 8.000)[/dim]",
        default=""
    ).strip()

    # Notas
    notas = Prompt.ask(
        "[bold]Notas/Observações[/bold] [dim](opcional)[/dim]",
        default=""
    ).strip()

    # Confirma e adiciona
    console.print(f"\n[dim]Adicionando: {empresa} - {cargo} ({status})...[/dim]")
    resultado = rastreador.adicionar_vaga(
        empresa=empresa,
        cargo=cargo,
        status=status,
        data_candidatura=data_input,
        salario=salario,
        notas=notas
    )

    if resultado:
        console.print("[bold green]✓ Vaga adicionada com sucesso![/bold green]")


def menu_atualizar_status(rastreador: RastreadorVagas) -> None:
    """Interação para atualizar o status de uma vaga."""
    console.print("\n[bold yellow]🔄 Atualizar Status de Vaga[/bold yellow]\n")

    # Lista as vagas primeiro
    vagas = rastreador.listar_vagas()
    if not vagas:
        console.print("[yellow]Nenhuma vaga cadastrada ainda.[/yellow]")
        return

    rastreador.exibir_tabela(vagas)

    identificador = Prompt.ask("\n[bold]Digite o ID ou nome da empresa[/bold]").strip()
    if not identificador:
        return

    # Escolhe novo status
    console.print("\n[bold]Novo Status:[/bold]")
    for i, status in enumerate(config.STATUS_VALIDOS, 1):
        emoji = config.STATUS_EMOJIS.get(status, "")
        cor = config.STATUS_CORES.get(status, "white")
        console.print(f"  [{cor}]{i}. {emoji} {status}[/{cor}]")

    opcao = Prompt.ask(
        "Escolha",
        choices=[str(i) for i in range(1, len(config.STATUS_VALIDOS) + 1)]
    )
    novo_status = config.STATUS_VALIDOS[int(opcao) - 1]

    rastreador.atualizar_status(identificador, novo_status)


def menu_listar(rastreador: RastreadorVagas) -> None:
    """Interação para listar vagas com filtro opcional."""
    console.print("\n[bold]Filtrar por status? (deixe vazio para todas)[/bold]")
    for i, status in enumerate(config.STATUS_VALIDOS, 1):
        emoji = config.STATUS_EMOJIS.get(status, "")
        console.print(f"  {i}. {emoji} {status}")
    console.print("  0. Todas as vagas")

    opcao = Prompt.ask(
        "Escolha",
        choices=["0"] + [str(i) for i in range(1, len(config.STATUS_VALIDOS) + 1)],
        default="0"
    )

    if opcao == "0":
        vagas = rastreador.listar_vagas()
    else:
        status_filtro = config.STATUS_VALIDOS[int(opcao) - 1]
        vagas = rastreador.listar_vagas(status_filtro=status_filtro)

    console.print()
    rastreador.exibir_tabela(vagas)
    rastreador.exibir_resumo(rastreador.listar_vagas())  # Sempre mostra resumo total


def menu_principal() -> None:
    """Loop principal do menu interativo."""
    exibir_banner()
    rastreador = RastreadorVagas()

    while True:
        console.print("\n[bold cyan]O que deseja fazer?[/bold cyan]")
        console.print("  [green]1[/green] - Adicionar nova vaga")
        console.print("  [green]2[/green] - Listar vagas")
        console.print("  [green]3[/green] - Atualizar status de vaga")
        console.print("  [green]4[/green] - Ver resumo")
        console.print("  [red]0[/red] - Sair\n")

        opcao = Prompt.ask("[bold]Escolha[/bold]", choices=["0", "1", "2", "3", "4"], default="2")

        if opcao == "1":
            menu_adicionar_vaga(rastreador)

        elif opcao == "2":
            menu_listar(rastreador)

        elif opcao == "3":
            menu_atualizar_status(rastreador)

        elif opcao == "4":
            vagas = rastreador.listar_vagas()
            rastreador.exibir_resumo(vagas)

        elif opcao == "0":
            console.print("\n[bold cyan]Boa sorte na busca! 🍀[/bold cyan]\n")
            break


def main() -> None:
    """Função principal com suporte a argumentos de linha de comando."""
    parser = argparse.ArgumentParser(
        description="Rastreador de Vagas de Emprego",
        epilog="""
Exemplos:
  python main.py                              # Menu interativo
  python main.py --listar                     # Lista todas as vagas
  python main.py --listar --status Entrevista # Filtra por status
  python main.py --resumo                     # Exibe resumo
        """
    )

    parser.add_argument(
        "--listar", "-l",
        action="store_true",
        help="Lista todas as vagas"
    )
    parser.add_argument(
        "--status", "-s",
        type=str,
        choices=config.STATUS_VALIDOS,
        help="Filtra por status ao listar"
    )
    parser.add_argument(
        "--resumo", "-r",
        action="store_true",
        help="Exibe resumo das vagas por status"
    )

    args = parser.parse_args()
    rastreador = RastreadorVagas()

    if args.listar:
        exibir_banner()
        vagas = rastreador.listar_vagas(status_filtro=args.status)
        rastreador.exibir_tabela(vagas)
        if args.resumo:
            rastreador.exibir_resumo(rastreador.listar_vagas())
        return

    if args.resumo:
        exibir_banner()
        vagas = rastreador.listar_vagas()
        rastreador.exibir_resumo(vagas)
        return

    # Sem argumentos: menu interativo
    menu_principal()


if __name__ == "__main__":
    main()
