
# Imagem oficial do Python
FROM python:3.14-slim

# Define a pasta de trabalho dentro do container
WORKDIR /app

# Copia a lista de dependências
COPY requirements.txt .

# Instala as dependências
RUN pip install --no-cache-dir -r requirements.txt

# Copia o código da API
COPY app/ ./app/
COPY alembic.ini ./
COPY migrations/ ./migrations/

# Documenta a porta utilizada pela API
EXPOSE 8000

# Inicia o servidor FastAPI
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
