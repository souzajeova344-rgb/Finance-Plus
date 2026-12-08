
# 💰 Finance+

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=for-the-badge&logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-1572B6?style=for-the-badge&logo=css3&logoColor=white)

## 📖 Sobre o projeto

O Finance+ é um sistema web de controle financeiro pessoal,
desenvolvido com o objetivo de auxiliar os usuários na
organização de suas finanças, permitindo o acompanhamento
de receitas, despesas, categorias e limites de gastos.

O projeto foi desenvolvido para fins acadêmicos, aplicando
conceitos de programação, banco de dados, desenvolvimento
web, segurança e orientação a objetos.

## 🎯 Problema identificado

Muitas pessoas possuem dificuldades para controlar seus
gastos, organizar suas despesas e acompanhar sua situação
financeira.

O Finance+ busca solucionar esse problema centralizando
as informações financeiras em um sistema simples,
organizado e intuitivo.

## 🚀 Funcionalidades

- Cadastro de usuários.
- Login e logout.
- Proteção de senhas por hash.
- Controle individual de movimentações financeiras.
- Cadastro de receitas e despesas.
- Edição e exclusão de movimentações.
- Cálculo automático do saldo.
- Gerenciamento de categorias.
- Definição de limites de gastos.
- Dashboard financeiro.
- Resumo financeiro mensal e gráfico com filtro anual.
- Categorias predefinidas e personalizadas.
- Cadastro, edição e exclusão de categorias personalizadas e orçamentos.
- Acompanhamento dos gastos e do saldo restante por orçamento mensal.
- Relatórios com filtros por mês, ano, categoria e tipo.
- Gráficos de despesas por categoria.
- Exportação de relatórios em CSV.
- Visualização e ocultação da senha na tela de login.


## 📸 Interface do sistema

### Tela de login

Interface de autenticação dos usuários.

![Tela de login](screenshots/login.png)

### Dashboard financeiro

Visão geral do saldo, receitas, despesas e gráficos financeiros.

![Dashboard financeiro](screenshots/dashboard.png)

### Movimentações financeiras

Gerenciamento de receitas e despesas, permitindo cadastrar, editar e excluir movimentações.

![Movimentações financeiras](screenshots/movimentacoes.png)

---


## 🛠️ Tecnologias utilizadas

| Tecnologia | Finalidade |
|------------|------------|
| Python | Linguagem de programação |
| FastAPI | Desenvolvimento do backend |
| SQLModel | Modelagem e manipulação do banco |
| SQLAlchemy | Integração com o banco de dados |
| SQLite | Banco de dados |
| Jinja2 | Renderização de páginas HTML |
| HTML5 | Estrutura das páginas |
| CSS3 | Estilização da interface |
| JavaScript | Interatividade incorporada aos templates HTML |
| Chart.js 4.4.9 | Gráficos financeiros |
| Lucide 0.468.0 | Ícones da interface |
| Pwdlib / Argon2 | Hash de senhas |
| Starlette | Middleware de sessões |
| ItsDangerous | Assinatura das sessões |
| Python-Multipart | Processamento de formulários |
| Uvicorn | Servidor da aplicação |
| Git e GitHub | Controle de versão |

JavaScript é utilizado diretamente nos arquivos HTML.
Chart.js e Lucide são carregados por CDN e dependem
de acesso à internet para funcionar.

## 📂 Estrutura do projeto

```text
Finance-Plus/
├── static/
│   ├── favicon.svg
│   └── style.css
├── templates/
│   ├── cadastro.html
│   ├── categorias.html
│   ├── editar.html
│   ├── index.html
│   ├── login.html
│   ├── orcamentos.html
│   └── relatorios.html
├── .gitignore
├── database.py
├── main.py
├── models.py
├── requirements.txt
├── seguranca.py
└── README.md
```

## ⚙️ Como executar o projeto

### Pré-requisitos

- Python 3.10 ou superior (requisito de sintaxe; a compatibilidade das dependências pode variar).
- Git.

### 1. Clone o repositório

```bash
git clone https://github.com/souzajeova344-rgb/Finance-Plus.git
```

### 2. Acesse a pasta do projeto

```bash
cd Finance-Plus
```

### 3. Crie o ambiente virtual

```powershell
python -m venv .venv
```

### 4. Ative o ambiente virtual no Windows

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### 5. Instale as dependências

```powershell
python -m pip install -r requirements.txt
```

### 6. Configure a chave secreta

```powershell
$env:FINANCE_SECRET_KEY = (python -c "import secrets; print(secrets.token_hex(32))")
```

A chave é utilizada na proteção das sessões dos usuários.
Não compartilhe sua chave secreta.

Execute este comando novamente ao abrir um novo terminal;
uma nova chave invalida as sessões anteriores.

### 7. Execute o servidor

```powershell
python -m uvicorn main:app --reload
```

### 8. Acesse o sistema

Abra o navegador e acesse:

http://127.0.0.1:8000


## 📐 Diagrama de classes

O diagrama de classes representa a estrutura dos modelos
de dados do Finance+, apresentando seus atributos,
tipos de dados, relacionamentos e cardinalidades.

![Diagrama de classes](docs/diagrama-classes.png)

**Legenda dos relacionamentos:**

- 1: um registro.
- N: zero ou vários registros.
- 0..1: relacionamento opcional.


## 🗄️ Banco de dados

O sistema utiliza SQLite para armazenar as informações.

O arquivo do banco de dados é criado automaticamente
durante a inicialização da aplicação.

Por motivos de segurança e privacidade, o banco de dados
local não é enviado ao GitHub.

### Modelos de dados

| Modelo | Finalidade |
|--------|------------|
| `Usuario` | Dados de identificação e hash da senha |
| `Categoria` | Classificação das movimentações |
| `Movimentacao` | Registro de receitas e despesas |
| `Orcamento` | Limite mensal de gastos por usuário e categoria |

O sistema cria oito categorias predefinidas na
inicialização de um banco novo.

Os orçamentos acompanham os gastos, sem bloquear
o cadastro de despesas.

## 🔒 Segurança

O Finance+ utiliza mecanismos de segurança como:

- Armazenamento de senhas por hash Argon2.
- Autenticação de usuários.
- Sessões assinadas com duração configurada de uma hora.
- Separação das informações financeiras por usuário.
- Utilização de variável de ambiente para a chave secreta.

## 📚 Objetivos acadêmicos

- Aplicar conceitos de orientação a objetos.
- Desenvolver um sistema web funcional.
- Trabalhar com bancos de dados relacionais.
- Implementar operações CRUD.
- Implementar autenticação de usuários.
- Utilizar ferramentas de controle de versão.
- Integrar frontend e backend.

## 👨‍💻 Desenvolvedor

**Jeová de Souza Santana**

GitHub: [souzajeova344-rgb](https://github.com/souzajeova344-rgb)

## 📌 Status do projeto

Projeto acadêmico em desenvolvimento, destinado à
execução local.

As dependências não possuem versões fixadas no
requirements.txt.

Não se trata de uma aplicação auditada para produção.

---

**Finance+ — Organize suas finanças e tenha mais controle
sobre seu dinheiro.**
