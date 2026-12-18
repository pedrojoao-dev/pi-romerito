# Gerenciamento de Transportes Públicos — IFRN Campus Caicó

Aplicação web desenvolvida em **Python (Flask)**, **SQLAlchemy** e **SQLite** para centralizar informações sobre os transportes públicos (municipais, intermunicipais e universitários) utilizados pela comunidade acadêmica do IFRN Campus Caicó.

## Integrantes
- João Pedro de Oliveira Silva
- Isaac Barbosa da Costa
- Eduardo Pereira da Costa
- Heitor Emanuel Cavalcanti
- Joan Pietro Fernandes de Araújo
- André Nícolas de Oliveira Santos
- Pedro Henrique Oliveira de Araújo

**Orientador:** José Anderson Rodrigues Gomes dos Santos  
**Disciplina âncora:** Programação de Sistemas para Internet (PSI)

## Estrutura do Projeto

```text
transporte-ifrn-caico/
├── app.py                # Aplicação Flask e rotas (GET/POST)
├── models.py             # Modelos SQLAlchemy (Motorista 1:N Rota)
├── services.py           # Validações, regras de negócio e cálculo de resumo
├── seed.py               # Script reproduzível para criar e popular o banco SQLite
├── requirements.txt      # Dependências do projeto
├── DOSSIE_TECNICO.md     # Dossiê técnico completo (Parte 1)
├── static/
│   └── geo.js            # Integração opcional com Geolocation API
└── templates/
    ├── base.html         # Layout base (Bootstrap 5)
    ├── index.html        # Listagem de rotas, resumo, busca e filtros
    ├── form_rota.html    # Formulário de cadastro e edição de rota
    └── motoristas.html   # Cadastro e listagem de motoristas (entidade auxiliar)
```

## Como instalar e executar

1. Clone o repositório base (ou extraia este pacote dentro do repositório `biblioteca-n-1`):
   ```bash
   git clone https://github.com/joaohrx/biblioteca-n-1.git
   cd biblioteca-n-1
   ```

2. Crie e ative um ambiente virtual:
   ```bash
   python -m venv venv
   # Linux/macOS:
   source venv/bin/activate
   # Windows (PowerShell):
   venv\Scripts\Activate.ps1
   ```

3. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```

4. Crie o banco de dados SQLite e insira os dados fictícios de demonstração:
   ```bash
   python seed.py
   ```

5. Execute a aplicação:
   ```bash
   python app.py
   ```

6. Acesse no navegador: `http://127.0.0.1:5000`

## Documentação Técnica
Consulte o arquivo `DOSSIE_TECNICO.md` para visualizar modelagem, dicionário de dados, consultas SQL comentadas, matriz de rastreabilidade e registro de testes.
