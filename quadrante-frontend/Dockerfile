# Etapa 1: Construção do frontend
FROM node:22-alpine AS build

WORKDIR /app

COPY package*.json ./

RUN npm ci

COPY . .

# Gera a versão de produção
RUN npm run build


# Etapa 2: Servidor web Nginx
FROM nginx:alpine

# Copia os arquivos do React
COPY --from=build /app/dist /usr/share/nginx/html

# Substitui a configuração padrão do Nginx
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]

