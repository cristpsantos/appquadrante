# Quadrante Frontend

Frontend React + Vite para a API QUADRANTE.

## Requisitos
- Node.js e npm instalados no Ubuntu/WSL.
- API FastAPI executando em `http://localhost:8000`.
- CORS habilitado na API para `http://localhost:5173`.

## Instalação
1. Descompacte o projeto.
2. Entre na pasta:
   ```bash
   cd quadrante-frontend
   ```
3. Instale as dependências:
   ```bash
   npm install
   ```
4. Crie o arquivo `.env` a partir do exemplo:
   ```bash
   cp .env.example .env
   ```
5. Inicie o Vite:
   ```bash
   npm run dev
   ```
6. Abra `http://localhost:5173`.

## CORS no FastAPI
No `app/main.py`, adicione o middleware antes de registrar/usar os endpoints:

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

Não substitua seu `main.py` inteiro: apenas acrescente o import e o `add_middleware` logo após criar `app`.

## O que está conectado
- Consulta e cadastro de pessoas (`/pessoas`, `/pessoas/{cpf}`).
- Consulta/criação de vínculo conjugal (`/vinculos-conjugais`).
- Lista de encontros abertos (`/encontros`).
- Lista de equipes vinculadas ao encontro (`/equipes-encontros/`).
- Inscrição individual ou de casal (`/inscricoes/`).
- Painel de leitura de inscrições, alocações e coordenações.
- Cadastro básico de encontro e equipe.

## Limitações identificadas no OpenAPI atual
- **Login e autorização:** não há endpoint de autenticação. A rota `/admin` é apenas uma interface de administração e NÃO é protegida. Não publique essa área até implementar autenticação e autorização no backend.
- **Abertura/fechamento de inscrições:** o schema `EncontroUpdate` não expõe `inscricoes_abertas`, então o painel não consegue alternar esse estado. O frontend mostra a situação, mas não simula alteração.
- **PDF:** não há endpoint de geração/baixar PDF. A geração dos quadrantes por equipe precisa ser implementada no backend.
- **Dados detalhados das inscrições:** a listagem atual retorna IDs relacionados, não os nomes das pessoas/casais e equipe. Para uma tela administrativa completa, vale criar um endpoint consolidado de relatório.
- **Gerenciamento de alocações e coordenações:** por enquanto o painel exibe os registros existentes; formulários completos de criação/edição ficam para uma próxima etapa.

## Observações
- A tela pública só apresenta encontros cujo campo `inscricoes_abertas` está `true`.
- O cadastro de casal cria as pessoas que ainda não existem, cria o vínculo conjugal quando não encontra um vínculo ativo e então envia a inscrição.
- Os dados de sexo enviados precisam ser compatíveis com os valores aceitos pela validação/modelo do backend.
- O projeto não contém credenciais nem dados reais.
