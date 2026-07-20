FROM node:22-alpine

WORKDIR /app

COPY package*.json ./
RUN npm ci

COPY . .

ARG VITE_API_BASE_URL
ARG VITE_API_PREFIX=/api/v1
ENV VITE_API_BASE_URL=$VITE_API_BASE_URL
ENV VITE_API_PREFIX=$VITE_API_PREFIX

RUN npm run build

EXPOSE 8080

ENV HOST=0.0.0.0
ENV PORT=8080

CMD ["node", ".output/server/index.mjs"]
