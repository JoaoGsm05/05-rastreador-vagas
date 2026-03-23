"""
config.py - Configurações da aplicação
Carrega variáveis de ambiente do arquivo .env
"""

import os
from dotenv import load_dotenv

# Carrega as variáveis do arquivo .env se existir
load_dotenv()


class Config:
    """Classe de configuração da aplicação."""

    # Token de integração do Notion (opcional)
    NOTION_TOKEN: str = os.getenv("NOTION_TOKEN", "")

    # ID do banco de dados do Notion (opcional)
    NOTION_DATABASE_ID: str = os.getenv("NOTION_DATABASE_ID", "")

    # Arquivo local de armazenamento (quando Notion não está configurado)
    ARQUIVO_LOCAL: str = os.getenv("ARQUIVO_LOCAL", "vagas.json")

    # Define se o Notion está configurado
    @classmethod
    def notion_configurado(cls) -> bool:
        """Verifica se as credenciais do Notion estão configuradas."""
        return bool(cls.NOTION_TOKEN and cls.NOTION_DATABASE_ID)

    # Status de workflow das vagas
    STATUS_VALIDOS = [
        "Interesse",
        "Aplicado",
        "Entrevista",
        "Oferta",
        "Rejeitado"
    ]

    # Cores para cada status no terminal
    STATUS_CORES = {
        "Interesse": "cyan",
        "Aplicado": "blue",
        "Entrevista": "yellow",
        "Oferta": "green",
        "Rejeitado": "red"
    }

    # Emojis para cada status
    STATUS_EMOJIS = {
        "Interesse": "👀",
        "Aplicado": "📤",
        "Entrevista": "🤝",
        "Oferta": "🎉",
        "Rejeitado": "❌"
    }


# Instância global de configuração
config = Config()
