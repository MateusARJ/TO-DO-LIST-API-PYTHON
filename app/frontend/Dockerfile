# Contexto de build: a raiz do repositório.
FROM node:22-alpine AS build

WORKDIR /repo

COPY package.json package-lock.json ./
COPY app/frontend/package.json ./app/frontend/package.json
COPY app/backend/package.json ./app/backend/package.json
RUN npm ci --workspace @todo/frontend

COPY app/frontend ./app/frontend
# No contêiner o navegador fala só com o nginx, que repassa /api à API.
ENV VITE_API_URL=/api
RUN npm run build --workspace @todo/frontend

FROM nginxinc/nginx-unprivileged:1.29-alpine

ENV PORT=8080 API_URL=http://api:8000 NGINX_ENVSUBST_FILTER="^(PORT|API_URL)$"

COPY --from=build /repo/app/frontend/dist /usr/share/nginx/html
COPY app/frontend/nginx.conf.template /etc/nginx/templates/default.conf.template

EXPOSE 8080
