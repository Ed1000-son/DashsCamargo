FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Usuário sem privilégios para rodar a aplicação
RUN groupadd --system app && useradd --system --gid app --home /app app

WORKDIR /app

# Dependências antes do código: o cache do Docker só refaz o pip quando requirements.txt muda
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

# Diretório de uploads com dono correto. Volume nomeado herda essa permissão na primeira montagem.
RUN mkdir -p /data/uploads && chown -R app:app /data/uploads

USER app

EXPOSE 8000

# Aplica migrações e sobe o servidor. "exec" faz o uvicorn receber sinais de parada do Docker.
CMD ["sh", "-c", "alembic upgrade head && exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --proxy-headers"]