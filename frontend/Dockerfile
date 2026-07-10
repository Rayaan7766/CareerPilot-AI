# syntax=docker/dockerfile:1
#
# Built with the *repository root* as build context (see
# docker-compose.prod.yml: `context: .`, `dockerfile: frontend/Dockerfile`).
# That's what lets the final stage pull in ../nginx/nginx.conf, which is a
# deployment concern shared across services rather than something that
# belongs duplicated inside frontend/. Every COPY below is root-relative
# for the same reason.

FROM node:22-slim AS build

WORKDIR /app

COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci

COPY frontend/ .
RUN npm run build

# ---------------------------------------------------------------------------

FROM nginx:1.27-alpine AS runtime

COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx/nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD wget --quiet --tries=1 --spider http://localhost/ || exit 1
