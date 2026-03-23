# 💼 Rastreador de Vagas de Emprego

Aplicativo de linha de comando para rastrear candidaturas a vagas de emprego. Funciona localmente com JSON ou sincronizado com um banco de dados do Notion.

## 📋 Funcionalidades

- ➕ **Adicionar** candidaturas com empresa, cargo, data, salário e notas
- 📋 **Listar** vagas com filtros por status
- 🔄 **Atualizar** o status da candidatura
- 📊 **Resumo visual** por status com gráfico de barras
- 🔗 **Integração Notion** (opcional) para sync com seu banco de dados
- 💾 **Modo local** (JSON) quando Notion não está configurado

## 🔄 Fluxo de Status

```
👀 Interesse → 📤 Aplicado → 🤝 Entrevista → 🎉 Oferta
                                           ↘
                                         ❌ Rejeitado
```

## 🛠️ Tecnologias

| Tecnologia | Versão | Uso |
|------------|--------|-----|
| Python | 3.8+ | Linguagem principal |
| requests | 2.31.0 | Chamadas à API do Notion |
| python-dotenv | 1.0.0 | Variáveis de ambiente |
| rich | 13.7.0 | Interface colorida no terminal |

## 📦 Instalação

### 1. Clone o repositório
```bash
git clone https://github.com/seu-usuario/05-rastreador-vagas.git
cd 05-rastreador-vagas
```

### 2. Crie um ambiente virtual
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python -m venv venv
source venv/bin/activate
```

### 3. Instale as dependências
```bash
pip install -r requirements.txt
```

### 4. Configure as variáveis de ambiente (opcional para Notion)
```bash
cp .env.example .env
# Edite o .env com suas credenciais do Notion
```

## 🚀 Como Usar

### Menu interativo
```bash
python main.py
```

### Listar todas as vagas
```bash
python main.py --listar
python main.py -l
```

### Listar por status
```bash
python main.py --listar --status Entrevista
python main.py -l -s Aplicado
```

### Ver resumo
```bash
python main.py --resumo
python main.py -r
```

## 🔗 Configuração do Notion (Opcional)

Para sincronizar com o Notion, você precisa:

### 1. Criar uma integração
1. Acesse https://www.notion.so/my-integrations
2. Clique em "+ Nova Integração"
3. Dê um nome e salve
4. Copie o **Internal Integration Token**

### 2. Criar o banco de dados no Notion
Crie um banco de dados com as seguintes propriedades:
| Nome | Tipo |
|------|------|
| Empresa | Título |
| Cargo | Texto |
| Status | Select (com: Interesse, Aplicado, Entrevista, Oferta, Rejeitado) |
| Data de Candidatura | Data |
| Salário | Texto |
| Notas | Texto |

### 3. Conectar a integração ao banco
1. Abra o banco de dados no Notion
2. Clique em "..." > "Conexões" > Adicione sua integração

### 4. Obter o ID do banco de dados
Copie da URL: `https://notion.so/workspace/`**XXXXXXXXXXXXXXXX**`?v=...`

### 5. Configurar o .env
```env
NOTION_TOKEN=secret_xxxxxxxxxxxxx
NOTION_DATABASE_ID=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

## 📁 Estrutura do Projeto

```
05-rastreador-vagas/
├── main.py              # Menu interativo e CLI
├── tracker.py           # Lógica de gerenciamento de vagas
├── notion_client.py     # Integração com API do Notion
├── config.py            # Configurações e variáveis de ambiente
├── requirements.txt     # Dependências Python
├── .env.example         # Exemplo de configuração
├── .gitignore           # Arquivos ignorados pelo Git
└── README.md            # Este arquivo
```

## 📸 Screenshots

```
  💼  RASTREADOR DE VAGAS  💼

  Organize sua busca de emprego
  Modo: Local 💾

┌─────────────────────────────────────────────────────────────┐
│  💼 Rastreador de Vagas (5 registro(s))                    │
├──────────┬──────────┬────────────┬──────────────┬──────────┤
│ ID       │ Empresa  │ Cargo      │ Status       │ Data     │
├──────────┼──────────┼────────────┼──────────────┼──────────┤
│ a1b2c3d4 │ Google   │ Dev Python │ 🤝 Entrevista│ 20/03/24 │
│ e5f6g7h8 │ Amazon   │ Backend    │ 📤 Aplicado  │ 18/03/24 │
└──────────┴──────────┴────────────┴──────────────┴──────────┘

📊 Resumo por Status:
  👀 Interesse     · 0
  📤 Aplicado      █ 1
  🤝 Entrevista    █ 1
  🎉 Oferta        · 0
  ❌ Rejeitado     · 0
```

## 🤝 Contribuindo

1. Faça um fork do projeto
2. Crie uma branch (`git checkout -b feature/nova-funcionalidade`)
3. Commit suas mudanças (`git commit -m 'Adiciona nova funcionalidade'`)
4. Push para a branch (`git push origin feature/nova-funcionalidade`)
5. Abra um Pull Request

## 📄 Licença

Este projeto está sob a licença MIT.
