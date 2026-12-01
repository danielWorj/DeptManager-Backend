# Application Angular (SSR) servie par Node/Express
# Étape 1 : Build
FROM node:22-alpine AS build
WORKDIR /app

# URLs appelées par le navigateur (les ports sont publiés sur la machine hôte)
ARG API_URL=http://localhost:8080
ARG RAG_URL=http://localhost:5000

COPY package.json package-lock.json ./
RUN npm ci

COPY . .

# Remplace les URLs locales codées en dur par celles passées au build
RUN sed -i \
      -e "s#http://localhost:8080#${API_URL}#g" \
      -e "s#http://localhost:5000#${RAG_URL}#g" \
      src/app/Core/Constant/EndPoints.ts \
 && npm run build

# Étape 2 : Runtime
FROM node:22-alpine
WORKDIR /app
ENV NODE_ENV=production \
    PORT=4000

COPY --from=build /app/dist ./dist
COPY --from=build /app/node_modules ./node_modules
COPY package.json ./

EXPOSE 4000

CMD ["node", "dist/deptwebapp/server/server.mjs"]
