# --- Build stage ---
FROM node:20-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build
# Fails the image build if a literal key from the old bundle reaches dist/ (bug-928).
RUN node scripts/check-no-key.mjs dist

# --- Serve stage ---
FROM nginx:1.27-alpine
COPY --from=builder /app/dist /usr/share/nginx/html
# The image's envsubst step renders templates into conf.d at start; keys come from env.
COPY nginx/templates/default.conf.template /etc/nginx/templates/default.conf.template
COPY nginx/10-require-keys.sh /docker-entrypoint.d/10-require-keys.sh
COPY nginx/11-startup-info.sh /docker-entrypoint.d/11-startup-info.sh
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
