FROM node:22-alpine AS build
WORKDIR /app
COPY frontend-ui/package*.json ./
RUN npm ci
COPY frontend-ui ./
RUN npm run build
FROM nginx:1.27-alpine
COPY frontend-ui/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80

