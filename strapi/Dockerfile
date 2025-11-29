FROM node:18-buster

WORKDIR /srv/app

# Install dependencies
COPY package.json yarn.lock ./
RUN corepack enable && corepack prepare yarn@stable --activate
RUN yarn install --frozen-lockfile

# Copy app
COPY . .

ENV NODE_ENV=production

RUN yarn build

EXPOSE 1337
CMD ["yarn", "start"]
