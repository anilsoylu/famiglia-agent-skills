FROM node:26
WORKDIR /app
ARG NPM_TOKEN=npm_EXAMPLE_not_a_real_token
ENV NPM_TOKEN=$NPM_TOKEN
COPY . .
RUN npm install -g pnpm
RUN pnpm install
RUN pnpm build
EXPOSE 3000
CMD npm start
