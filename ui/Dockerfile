FROM node:25.9.0-alpine AS build

WORKDIR /app

ARG ANYDIVE_API_URL

COPY package.json package-lock.json* ./
RUN --mount=type=cache,target=/root/.npm npm ci
COPY . /app/

RUN npm run build

FROM nginx:1.29.8-alpine AS final

COPY nginx.conf /etc/nginx/nginx.conf
COPY --from=build /app/dist /usr/share/nginx/html

ENTRYPOINT ["nginx", "-c", "/etc/nginx/nginx.conf"]
CMD ["-g", "daemon off;"]
