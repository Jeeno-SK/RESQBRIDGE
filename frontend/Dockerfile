FROM node:22-bookworm-slim@sha256:bb1bfa8eeb0ecbb463fc52f1b689d147b73f53cc57ab6cf0d22eb27504e27070
WORKDIR /app/frontend
COPY frontend/package*.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/ ./
COPY contracts/ /app/contracts/
ARG VITE_RESQ_RELEASE_PROFILE=mvp
RUN npm run build && install -d -o node -g node node_modules/.vite-temp
USER node
CMD ["npm", "run", "preview"]
