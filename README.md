# Lightweight Personal AI Telegram Assistant

Um assistente pessoal de IA leve, seguro e auto-hospedado para o Telegram. Ele atua como uma ponte direta entre você e um modelo de linguagem (LLM) da OpenAI, utilizando LangChain para gerenciar o histórico de conversas e o uso de ferramentas (tools). Focado em simplicidade, não possui banco de dados, interface web ou frameworks pesados.

## Pré-requisitos

- Python 3.14
- Token de bot do Telegram (obtido via [@BotFather](https://t.me/botfather))
- Chave de API da OpenAI (API Key)

## Instalação

### Usando Docker (Recomendado)

1. Clone este repositório ou copie os arquivos para o seu servidor.
2. Copie o arquivo de exemplo das variáveis de ambiente:
   ```bash
   cp .env.example .env
   ```
3. Preencha o arquivo `.env` com suas credenciais.
4. Inicie o bot com Docker Compose:
   ```bash
   docker-compose up -d
   ```

### Instalação Manual

1. Clone este repositório ou copie os arquivos para o seu servidor.
2. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```
3. Copie o arquivo de exemplo das variáveis de ambiente:
   ```bash
   cp .env.example .env
   ```
4. Preencha o arquivo `.env` com suas credenciais (veja as instruções abaixo).
5. Inicie o bot:
   ```bash
   python src/bot.py
   ```

## Como criar o bot no Telegram

1. Abra o Telegram e inicie uma conversa com o [@BotFather](https://t.me/botfather).
2. Envie o comando `/newbot`.
3. Escolha um nome e um username para o seu bot.
4. O BotFather fornecerá um **Token de Acesso** (ex: `123456789:ABCdefGHIjklMNOpqrSTUvwxYZ`). Copie este token e cole na variável `TELEGRAM_BOT_TOKEN` no seu arquivo `.env`.

## Como descobrir seu Telegram User ID

Para garantir a segurança, o bot só responde aos usuários listados na variável `ALLOWED_USERS`.

1. Inicie uma conversa com o bot [@userinfobot](https://t.me/userinfobot) no Telegram.
2. Ele responderá com o seu `Id` (um número como `123456789`).
3. Adicione este número à variável `ALLOWED_USERS` no arquivo `.env`. Se quiser permitir mais de um usuário, separe os IDs por vírgula.

## Como trocar o modelo da OpenAI

Por padrão, o bot utiliza o modelo `gpt-4.1-mini`. Para alterar, basta editar a variável `OPENAI_MODEL` no arquivo `.env`. Por exemplo:

```env
OPENAI_MODEL=gpt-4o
```

## Como adicionar ferramentas (tools) ao agente

O bot está preparado para utilizar ferramentas (tools) do LangChain. Para adicionar uma nova ferramenta:

1. Abra o arquivo `src/agent.py`.
2. Crie sua função decorada com `@tool` (há um exemplo comentado no código).
3. Adicione a função à lista `tools = [sua_ferramenta]`.
   O LangChain e a OpenAI cuidarão do resto, permitindo que o assistente chame a ferramenta quando necessário.

## Opcional: Rodar como serviço Systemd (Linux)

Para manter o bot rodando em segundo plano e iniciar automaticamente com o sistema, crie um arquivo de serviço:

1. Crie o arquivo `/etc/systemd/system/telegram-ai-bot.service`:

   ```ini
   [Unit]
   Description=Telegram AI Assistant
   After=network.target

   [Service]
   User=seu_usuario
   WorkingDirectory=/caminho/para/o/telegram-assistant
   ExecStart=/caminho/para/o/telegram-assistant/venv/bin/python src/bot.py
   Restart=always

   [Install]
   WantedBy=multi-user.target
   ```

2. Ative e inicie o serviço:
   ```bash
   sudo systemctl enable telegram-ai-bot
   sudo systemctl start telegram-ai-bot
   ```
