FROM node:20-slim AS builder

WORKDIR /app

COPY package*.json ./
RUN npm ci

COPY . .

# Build-time env vars (baked into SvelteKit static bundle)
ARG PUBLIC_API_URL
ARG PUBLIC_WS_URL
ARG PUBLIC_FRONTEND_URL
ENV PUBLIC_API_URL=$PUBLIC_API_URL
ENV PUBLIC_WS_URL=$PUBLIC_WS_URL
ENV PUBLIC_FRONTEND_URL=$PUBLIC_FRONTEND_URL

RUN NODE_ENV=production npm run build

# ── Production image ──────────────────────────────────────────────
FROM node:20-slim

WORKDIR /app

COPY --from=builder /app/build build/
COPY --from=builder /app/node_modules node_modules/
COPY package.json .

EXPOSE 3000

ENV NODE_ENV=production
ENV PORT=3000

CMD ["node", "build"]
