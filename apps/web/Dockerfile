FROM node:24-alpine

WORKDIR /workspace

COPY package.json /workspace/package.json
COPY apps/web/package.json /workspace/apps/web/package.json
RUN npm install

COPY apps/web /workspace/apps/web

WORKDIR /workspace/apps/web
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0", "--port", "5173"]
