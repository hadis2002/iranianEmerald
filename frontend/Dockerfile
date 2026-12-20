FROM public.ecr.aws/docker/library/node:22-alpine AS dependencies
WORKDIR /app
COPY package*.json ./
RUN npm install -g npm@11.6.1 && npm ci
FROM dependencies AS build
COPY . .
RUN npm run build
FROM public.ecr.aws/docker/library/node:22-alpine AS runtime
WORKDIR /app
COPY --from=build --chown=node:node /app/.output ./.output
USER node
EXPOSE 3000
CMD ["node", ".output/server/index.mjs"]
