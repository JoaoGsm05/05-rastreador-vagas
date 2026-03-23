"""
tracker.py - Lógica central do rastreador de vagas
Gerencia vagas localmente (JSON) ou no Notion, dependendo da configuração
"""

import json
import os
import uuid
from datetime import datetime
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text

from config import config

console = Console()


class RastreadorVagas:
    """
    Rastreador de vagas de emprego.
    Funciona com armazenamento local (JSON) ou com o Notion.
    """

    def __init__(self):
        """Inicializa o rastreador verificando qual modo usar."""
        self.usar_notion = config.notion_configurado()

        if self.usar_notion:
            from notion_client import NotionClient
            self.notion = NotionClient()
            console.print("[green]✓ Modo Notion ativado![/green]")
        else:
            console.print(
                "[yellow]⚠ Modo local ativado "
                f"(arquivo: {config.ARQUIVO_LOCAL})[/yellow]"
            )

    # ============================================================
    # OPERAÇÕES DE ARMAZENAMENTO LOCAL
    # ============================================================

    def _carregar_local(self) -> list[dict]:
        """Carrega vagas do arquivo JSON local."""
        if not os.path.exists(config.ARQUIVO_LOCAL):
            return []
        try:
            with open(config.ARQUIVO_LOCAL, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return []

    def _salvar_local(self, vagas: list[dict]) -> None:
        """Salva a lista de vagas no arquivo JSON local."""
        try:
            with open(config.ARQUIVO_LOCAL, "w", encoding="utf-8") as f:
                json.dump(vagas, f, ensure_ascii=False, indent=2)
        except IOError as e:
            console.print(f"[red]Erro ao salvar arquivo local: {e}[/red]")

    def _gerar_id(self) -> str:
        """Gera um ID único para vagas no modo local."""
        return str(uuid.uuid4())[:8]

    # ============================================================
    # OPERAÇÕES CRUD
    # ============================================================

    def adicionar_vaga(
        self,
        empresa: str,
        cargo: str,
        status: str = "Interesse",
        data_candidatura: str = None,
        salario: str = "",
        notas: str = ""
    ) -> dict | None:
        """
        Adiciona uma nova vaga ao rastreador.

        Args:
            empresa: Nome da empresa
            cargo: Cargo/posição
            status: Status inicial (padrão: Interesse)
            data_candidatura: Data no formato YYYY-MM-DD (padrão: hoje)
            salario: Faixa salarial
            notas: Observações adicionais

        Returns:
            Dicionário com a vaga criada ou None em caso de erro
        """
        # Validações
        if not empresa.strip():
            console.print("[red]Erro: Nome da empresa é obrigatório.[/red]")
            return None

        if not cargo.strip():
            console.print("[red]Erro: Nome do cargo é obrigatório.[/red]")
            return None

        if status not in config.STATUS_VALIDOS:
            console.print(f"[red]Status inválido. Use: {', '.join(config.STATUS_VALIDOS)}[/red]")
            return None

        if not data_candidatura:
            data_candidatura = datetime.now().strftime("%Y-%m-%d")

        vaga = {
            "empresa": empresa.strip(),
            "cargo": cargo.strip(),
            "status": status,
            "data_candidatura": data_candidatura,
            "salario": salario.strip(),
            "notas": notas.strip()
        }

        if self.usar_notion:
            resultado = self.notion.criar_vaga(vaga)
            if resultado:
                console.print(f"[green]✓ Vaga adicionada no Notion: {empresa} - {cargo}[/green]")
                return resultado
            return None
        else:
            # Modo local
            vagas = self._carregar_local()
            vaga["id"] = self._gerar_id()
            vaga["criado_em"] = datetime.now().strftime("%d/%m/%Y %H:%M")
            vagas.append(vaga)
            self._salvar_local(vagas)
            console.print(f"[green]✓ Vaga salva localmente: {empresa} - {cargo}[/green]")
            return vaga

    def listar_vagas(self, status_filtro: str = None) -> list[dict]:
        """
        Lista todas as vagas, com filtro opcional por status.

        Args:
            status_filtro: Status para filtrar (opcional)

        Returns:
            Lista de vagas
        """
        if self.usar_notion:
            vagas = self.notion.listar_vagas()
        else:
            vagas = self._carregar_local()

        if status_filtro and status_filtro in config.STATUS_VALIDOS:
            vagas = [v for v in vagas if v.get("status") == status_filtro]

        return vagas

    def atualizar_status(self, identificador: str, novo_status: str) -> bool:
        """
        Atualiza o status de uma vaga.

        Args:
            identificador: ID da vaga (local) ou nome da empresa
            novo_status: Novo status para a vaga

        Returns:
            True se atualizado com sucesso, False caso contrário
        """
        if novo_status not in config.STATUS_VALIDOS:
            console.print(f"[red]Status inválido. Opções: {', '.join(config.STATUS_VALIDOS)}[/red]")
            return False

        if self.usar_notion:
            vagas = self.notion.listar_vagas()
            # Busca por empresa (busca parcial case-insensitive)
            matches = [
                v for v in vagas
                if identificador.lower() in v.get("empresa", "").lower()
            ]

            if not matches:
                console.print(f"[yellow]Nenhuma vaga encontrada para '{identificador}'[/yellow]")
                return False

            if len(matches) > 1:
                console.print(f"[yellow]Múltiplas vagas encontradas. Seja mais específico:[/yellow]")
                for v in matches:
                    console.print(f"  - {v['empresa']} ({v['cargo']})")
                return False

            resultado = self.notion.atualizar_vaga(
                matches[0]["notion_id"],
                {**matches[0], "status": novo_status}
            )
            if resultado:
                console.print(
                    f"[green]✓ Status de {matches[0]['empresa']} atualizado para {novo_status}[/green]"
                )
                return True
            return False
        else:
            # Modo local
            vagas = self._carregar_local()
            encontrada = False

            for vaga in vagas:
                if (vaga.get("id") == identificador or
                        identificador.lower() in vaga.get("empresa", "").lower()):
                    vaga["status"] = novo_status
                    vaga["atualizado_em"] = datetime.now().strftime("%d/%m/%Y %H:%M")
                    encontrada = True
                    console.print(
                        f"[green]✓ Status de {vaga['empresa']} atualizado para {novo_status}[/green]"
                    )
                    break

            if encontrada:
                self._salvar_local(vagas)
                return True
            else:
                console.print(f"[yellow]Vaga não encontrada: {identificador}[/yellow]")
                return False

    def exibir_tabela(self, vagas: list[dict]) -> None:
        """
        Exibe as vagas em formato de tabela colorida.

        Args:
            vagas: Lista de vagas para exibir
        """
        if not vagas:
            console.print("[yellow]Nenhuma vaga encontrada.[/yellow]")
            return

        tabela = Table(
            title=f"💼 Rastreador de Vagas ({len(vagas)} registro(s))",
            show_header=True,
            header_style="bold cyan",
            border_style="blue",
            show_lines=True
        )

        tabela.add_column("ID", style="dim", width=10)
        tabela.add_column("Empresa", style="white bold", width=20)
        tabela.add_column("Cargo", style="white", width=22)
        tabela.add_column("Status", width=14, justify="center")
        tabela.add_column("Data", style="dim", width=12)
        tabela.add_column("Salário", style="green", width=15)
        tabela.add_column("Notas", style="dim", width=20)

        for vaga in vagas:
            status = vaga.get("status", "Interesse")
            cor = config.STATUS_CORES.get(status, "white")
            emoji = config.STATUS_EMOJIS.get(status, "")

            id_exibir = vaga.get("id", vaga.get("notion_id", ""))[:8]

            # Formata data
            data = vaga.get("data_candidatura", "")
            if data and "-" in data:
                partes = data.split("-")
                if len(partes) == 3:
                    data = f"{partes[2]}/{partes[1]}/{partes[0]}"

            # Limita notas para caber na tabela
            notas = vaga.get("notas", "")
            if len(notas) > 25:
                notas = notas[:22] + "..."

            tabela.add_row(
                id_exibir,
                vaga.get("empresa", "N/A"),
                vaga.get("cargo", "N/A"),
                f"[{cor}]{emoji} {status}[/{cor}]",
                data,
                vaga.get("salario", "") or "[dim]N/A[/dim]",
                notas or "[dim]—[/dim]"
            )

        console.print(tabela)

    def exibir_resumo(self, vagas: list[dict]) -> None:
        """
        Exibe um resumo estatístico das vagas por status.

        Args:
            vagas: Lista de todas as vagas
        """
        if not vagas:
            return

        contagem = {}
        for status in config.STATUS_VALIDOS:
            contagem[status] = sum(1 for v in vagas if v.get("status") == status)

        console.print("\n[bold white]📊 Resumo por Status:[/bold white]")
        for status in config.STATUS_VALIDOS:
            qtd = contagem.get(status, 0)
            cor = config.STATUS_CORES.get(status, "white")
            emoji = config.STATUS_EMOJIS.get(status, "")
            barra = "█" * qtd if qtd > 0 else "·"
            console.print(
                f"  [{cor}]{emoji} {status:<12}[/{cor}] "
                f"[{cor}]{barra}[/{cor}] "
                f"[dim]{qtd}[/dim]"
            )

        console.print(f"\n  [white bold]Total: {len(vagas)} vaga(s)[/white bold]")
