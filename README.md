# 🔗 Cielo Links

Ferramenta desktop interna para geração de links de pagamento via API da Cielo, desenvolvida para uso no **Hotel Aconchego do Velho Chico**.

---

## 📋 Sobre o projeto

O Cielo Links surgiu da necessidade de agilizar o processo de cobrança do hotel, eliminando etapas manuais e reduzindo erros operacionais. Com ele, a equipe consegue gerar links de pagamento personalizados em segundos, diretamente pelo computador, sem precisar acessar o portal da Cielo.

### Funcionalidades

- Geração de links de pagamento via API Cielo (Link de Pagamento Cielo)
- Identificação do usuário que gerou cada link (rastreabilidade)
- Histórico completo dos links gerados, com data, valor e responsável
- Validação de campos em tempo real, com erros exibidos inline
- Cópia do link gerado com um clique
- Cache local do token de autenticação (renovação automática a cada 20 minutos)
- Logs com rotação automática de arquivo

### Onde está sendo utilizado

O sistema está em uso no **Hotel Aconchego do Velho Chico**, localizado em Alagoas/AL. É utilizado pela equipe de recepção e gestão para enviar links de pagamento a hóspedes por WhatsApp, e-mail ou qualquer outro canal, de forma rápida e rastreável.

---

## 🛠️ Stack

| Camada | Tecnologia |
|---|---|
| Linguagem | Python 3.11+ |
| Interface gráfica | PyQt6 |
| Banco de dados | SQLite3 (nativo do Python) |
| Requisições HTTP | Requests |
| Variáveis de ambiente | python-dotenv |
| Empacotamento | PyInstaller |
| API de pagamento | Cielo Link de Pagamento v1 |

---

## 📁 Estrutura do projeto

```
cielo_links/
├── assets/
│   ├── icon.ico           # Ícone da janela e do .exe
│   └── icon.png           # Logo exibida na tela de login
├── core/
│   ├── config.py          # Configurações globais e constantes
│   ├── logger.py          # Logger com rotação de arquivo
│   └── validacoes.py      # Validações dos campos do formulário
├── db/
│   └── database.py        # Criação do banco e funções de usuários
├── services/
│   ├── autenticacao.py    # Autenticação OAuth2 na API Cielo
│   ├── token_manager.py   # Cache do token no SQLite
│   └── pagamento.py       # Geração do link e salvamento no histórico
├── ui/
│   ├── login_window.py    # Tela de identificação do usuário
│   └── main_window.py     # Janela principal (formulário + histórico)
├── main.py                # Ponto de entrada da aplicação
├── requirements.txt       # Dependências do projeto
├── cielo_links.spec       # Configuração do PyInstaller
├── .env.example           # Modelo do arquivo de credenciais
└── .gitignore
```

---

## ⚙️ Instalação e configuração

### Pré-requisitos

- Python 3.11 ou superior
- Credenciais da API Cielo (Client ID e Client Secret)
  - Acesse: [https://developercielo.github.io/manual/linkdepagamentos5](https://developercielo.github.io/manual/linkdepagamentos5)

### 1. Clone o repositório

```bash
git clone https://github.com/seu-usuario/cielo-links.git
cd cielo-links
```

### 2. Crie e ative um ambiente virtual

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# Linux/macOS
source .venv/bin/activate
```

### 3. Instale as dependências

```bash
pip install -r requirements.txt
```

### 4. Configure as credenciais

Copie o arquivo de exemplo e preencha com suas credenciais:

```bash
cp env.example .env
```

Edite o `.env`:

```env
CIELO_CLIENT_ID=seu_client_id_aqui
CIELO_CLIENT_SECRET=seu_client_secret_aqui
```

### 5. Adicione os assets

Coloque os arquivos de ícone na pasta `assets/`:

```
assets/
├── icon.ico   # usado na janela e na barra de tarefas
└── icon.png   # exibido na tela de login
```

---

## ▶️ Como rodar

```bash
python main.py
```

Na primeira execução, o banco de dados `cielo.db` será criado automaticamente na raiz do projeto.

---

## 📦 Empacotando como .exe (Windows)

### 1. Instale o PyInstaller

```bash
pip install pyinstaller
```

### 2. Gere o executável

```bash
pyinstaller cielo_links.spec
```

O `.exe` será gerado em `dist/CieloLinks.exe`.

> **Dica:** Para reduzir o tamanho do executável, instale o [UPX](https://upx.github.io/) e adicione o caminho ao PATH — o PyInstaller o detecta automaticamente.

---

## 🗄️ Banco de dados

O banco `cielo.db` (SQLite) é criado automaticamente e contém três tabelas:

| Tabela | Descrição |
|---|---|
| `token` | Armazena o token de autenticação da Cielo em cache |
| `usuarios` | Lista de usuários cadastrados para identificação |
| `historico_links` | Registro de todos os links gerados, com responsável |

O banco fica na raiz do projeto em desenvolvimento, e na mesma pasta do `.exe` em produção.

---

## 📄 Logs

Os logs são salvos em `logs/cielo_links.log`, com rotação automática:

- Tamanho máximo por arquivo: **2 MB**
- Backups mantidos: **5 arquivos**
- Nível no arquivo: `DEBUG` (tudo)
- Nível no console: `INFO` (sem ruído de debug)

---

## 🔒 Segurança

- As credenciais da Cielo ficam exclusivamente no `.env`, que está no `.gitignore`
- O token de autenticação é armazenado localmente no SQLite e renovado automaticamente
- Nenhuma credencial é exposta em logs ou na interface

---

## 📝 Licença

Uso interno — Hotel Aconchego do Velho Chico.