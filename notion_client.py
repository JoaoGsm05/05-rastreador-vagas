"""
notion_client.py - Integração com a API do Notion
Gerencia a sincronização de vagas com um banco de dados Notion
"""

import requests
from datetime import datetime
from rich.console import Console

from config import config

console = Console()

# URL base da API do Notion
NOTION_API_URL = "https://api.notion.com/v1"
NOTION_VERSION = "2022-06-28"


class NotionClient:
    """
    Cliente para interagir com a API do Notion.
    Gerencia operações CRUD em um banco de dados Notion.
    """

    def __init__(self):
        """Inicializa o cliente com as credenciais configuradas."""
        self.token = config.NOTION_TOKEN
        self.database_id = config.NOTION_DATABASE_ID
        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json",
            "Notion-Version": NOTION_VERSION
        }

    def _fazer_requisicao(self, metodo: str, endpoint: str, dados: dict = None) -> dict | None:
        """
        Realiza uma requisição à API do Notion.

        Args:
            metodo: Método HTTP (GET, POST, PATCH)
            endpoint: Endpoint da API
            dados: Corpo da requisição (opcional)

        Returns:
            Resposta da API como dicionário ou None em caso de erro
        """
        url = f"{NOTION_API_URL}/{endpoint}"

        try:
            resposta = requests.request(
                method=metodo,
                url=url,
                headers=self.headers,
                json=dados,
                timeout=15
            )
            resposta.raise_for_status()
            return resposta.json()

        except requests.exceptions.ConnectionError:
            console.print("[red]Erro: Sem conexão com a internet para acessar o Notion.[/red]")
            return None
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 401:
                console.print("[red]Erro: Token do Notion inválido ou expirado.[/red]")
            elif e.response.status_code == 404:
                console.print("[red]Erro: Banco de dados do Notion não encontrado. Verifique o ID.[/red]")
            else:
                console.print(f"[red]Erro HTTP {e.response.status_code}: {e}[/red]")
            return None
        except Exception as e:
            console.print(f"[red]Erro inesperado ao acessar Notion: {e}[/red]")
            return None

    def _vaga_para_notion(self, vaga: dict) -> dict:
        """
        Converte um dicionário de vaga para o formato de propriedades do Notion.

        Args:
            vaga: Dicionário com dados da vaga

        Returns:
            Dicionário no formato de propriedades do Notion
        """
        return {
            "Empresa": {
                "title": [{"text": {"content": vaga.get("empresa", "")}}]
            },
            "Cargo": {
                "rich_text": [{"text": {"content": vaga.get("cargo", "")}}]
            },
            "Status": {
                "select": {"name": vaga.get("status", "Interesse")}
            },
            "Data de Candidatura": {
                "date": {
                    "start": vaga.get("data_candidatura", datetime.now().strftime("%Y-%m-%d"))
                } if vaga.get("data_candidatura") else None
            },
            "Salário": {
                "rich_text": [{"text": {"content": vaga.get("salario", "")}}]
            },
            "Notas": {
                "rich_text": [{"text": {"content": vaga.get("notas", "")}}]
            }
        }

    def _notion_para_vaga(self, pagina: dict) -> dict:
        """
        Converte uma página do Notion para um dicionário de vaga.

        Args:
            pagina: Dados de uma página do Notion

        Returns:
            Dicionário com dados da vaga
        """
        props = pagina.get("properties", {})

        def extrair_texto(prop, tipo="rich_text"):
            itens = prop.get(tipo, [])
            if itens:
                return itens[0].get("text", {}).get("content", "")
            return ""

        empresa = ""
        if "Empresa" in props:
            empresa = extrair_texto(props["Empresa"], "title")

        status = ""
        if "Status" in props and props["Status"].get("select"):
            status = props["Status"]["select"].get("name", "")

        data = ""
        if "Data de Candidatura" in props and props["Data de Candidatura"].get("date"):
            data = props["Data de Candidatura"]["date"].get("start", "")

        return {
            "notion_id": pagina.get("id", ""),
            "empresa": empresa,
            "cargo": extrair_texto(props.get("Cargo", {})),
            "status": status,
            "data_candidatura": data,
            "salario": extrair_texto(props.get("Salário", {})),
            "notas": extrair_texto(props.get("Notas", {}))
        }

    def listar_vagas(self) -> list[dict]:
        """
        Lista todas as vagas do banco de dados Notion.

        Returns:
            Lista de dicionários com as vagas
        """
        resultado = self._fazer_requisicao(
            "POST",
            f"databases/{self.database_id}/query",
            {"sorts": [{"property": "Data de Candidatura", "direction": "descending"}]}
        )

        if not resultado:
            return []

        vagas = []
        for pagina in resultado.get("results", []):
            vagas.append(self._notion_para_vaga(pagina))

        return vagas

    def criar_vaga(self, vaga: dict) -> dict | None:
        """
        Cria uma nova vaga no banco de dados Notion.

        Args:
            vaga: Dados da vaga a ser criada

        Returns:
            Dados da vaga criada ou None em caso de erro
        """
        propriedades = self._vaga_para_notion(vaga)

        # Remove propriedades None
        propriedades = {k: v for k, v in propriedades.items() if v is not None}

        dados = {
            "parent": {"database_id": self.database_id},
            "properties": propriedades
        }

        resultado = self._fazer_requisicao("POST", "pages", dados)

        if resultado:
            return self._notion_para_vaga(resultado)
        return None

    def atualizar_vaga(self, notion_id: str, dados_atualizacao: dict) -> dict | None:
        """
        Atualiza uma vaga existente no Notion.

        Args:
            notion_id: ID da página no Notion
            dados_atualizacao: Campos a serem atualizados

        Returns:
            Dados da vaga atualizada ou None em caso de erro
        """
        propriedades = self._vaga_para_notion(dados_atualizacao)
        propriedades = {k: v for k, v in propriedades.items() if v is not None}

        resultado = self._fazer_requisicao(
            "PATCH",
            f"pages/{notion_id}",
            {"properties": propriedades}
        )

        if resultado:
            return self._notion_para_vaga(resultado)
        return None
