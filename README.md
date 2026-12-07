# Polo Fitnes

Sistema web desenvolvido em Django para gerenciar alunos, instrutores, exercícios, planos e treinos de uma academia.

## Requisitos

- Python 3.12 ou superior
- Git

O projeto usa SQLite por padrão. O Django cria o arquivo `db.sqlite3` na primeira execução das migrações.

## Clonar o repositório

```bash
git clone https://github.com/allvez-1/Polo-Fitnes.git
cd Polo-Fitnes
```

## Criar o ambiente virtual e instalar dependências

### Windows (PowerShell)

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Se o PowerShell bloquear a ativação do ambiente virtual, permita scripts locais para a sessão atual e tente ativá-lo novamente:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### Linux ou macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Preparar o banco de dados

Com o ambiente virtual ativado, aplique as migrações:

```bash
python manage.py migrate
```

## Criar o superusuário inicial

Crie uma conta administrativa para acessar o painel do Django:

```bash
python manage.py createsuperuser
```

Informe o nome de usuário, e-mail e senha solicitados no terminal. Depois de iniciar o servidor, entre em `http://127.0.0.1:8000/admin/` com essas credenciais.

O superusuário pode administrar os cadastros e aprovar solicitações de acesso. Contas criadas pelo formulário público ficam inativas até serem aprovadas. Na aprovação, o sistema cria o cadastro de aluno/instrutor com os dados solicitados ou associa a conta a um perfil existente com o mesmo CPF. Solicitações antigas sem dados de perfil precisam ser completadas pelo administrador antes da aprovação.

## Recuperação de senha

Na tela de login, use **Esqueceu a senha?** e informe o e-mail da conta. Por padrão, durante o desenvolvimento, Django imprime a mensagem com o link de redefinição no terminal onde `runserver` está executando. Para enviar mensagens reais, configure `EMAIL_BACKEND` como `django.core.mail.backends.smtp.EmailBackend` e defina `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `EMAIL_USE_TLS` ou `EMAIL_USE_SSL` e `DEFAULT_FROM_EMAIL` como variáveis de ambiente. Não coloque credenciais SMTP no repositório.

## Executar localmente

```bash
python manage.py runserver
```

Abra `http://127.0.0.1:8000/` no navegador. O servidor de desenvolvimento pode ser interrompido com `Ctrl+C`.

## Funcionalidades

- CRUD de alunos, instrutores, exercícios, planos e treinos.
- Associação de alunos a treinos e de exercícios a treinos.
- Autenticação, permissões de acesso e páginas de detalhes.
- Cadastro público com aprovação de superusuário.
- Pesquisa nos principais cadastros e contadores no painel.

## Estrutura do projeto

- `setup/`: configurações, rotas, autenticação e solicitações de acesso.
- `alunos/`, `instrutor/`, `exercicios/`, `planos/` e `treinos/`: modelos, formulários, views e migrações dos módulos.
- `templates/`: páginas HTML.
- `static/`: CSS, JavaScript e demais arquivos estáticos.
- `diagrama.png`: diagrama de classes do sistema.

## Verificações

Execute a suíte automatizada e a verificação de configuração do Django:

```bash
python manage.py test
python manage.py check
```

Para conferir se há alterações de modelos sem migração:

```bash
python manage.py makemigrations --check --dry-run
```

## Dependências

As dependências Python e versões usadas pelo projeto estão listadas em [`requirements.txt`](requirements.txt). O banco local e o ambiente virtual (`.venv/`) não devem ser enviados ao repositório.

## Diagrama de classes

![Diagrama de classes do Polo Fitnes](diagrama.png)
