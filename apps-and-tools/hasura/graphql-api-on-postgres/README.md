# Build a GraphQL API on Postgres with Hasura

Part of [frudevplus](../../../README.md). Get just this project:

```bash
git clone --depth 1 https://github.com/fru-dev3/frudevplus.git
cd frudevplus/apps-and-tools/hasura/graphql-api-on-postgres
```

Companion files for the tutorial "Hasura Tutorial: Build a GraphQL API on Postgres, Step by Step".

Kettle Ridge is a made-up company and all data is made up.

## What is in this folder

- `compose.yaml`: Postgres and Hasura, bound to this computer only.
- `.env.example`: the two secrets the compose file needs. `steps/02-start.sh` makes real ones for you.
- `steps/`: install, start, remove.
- `sql/01-products.sql`: the SQL pasted in the film.
- `queries/`: the GraphQL queries and the mutation.
- `answer-key.md`: what you should see.

## Versions in the film

- Hasura Community Edition 2.51.10 (`hasura/graphql-engine:v2.51.10-ce`)
- `postgres:17.12`
- Docker 29.1.3, Docker Compose 2.40.3
- Ubuntu 24.04, 4 CPU cores, 8 GB memory, Firefox

## Steps in film order

### 1. Start

1. Run `steps/01-install.sh`, then log out and in.
2. In this folder, run `steps/02-start.sh`.
3. Open `http://localhost:8080/console` and enter the admin secret from `.env`. Keep `.env` private.
4. Top right, the user icon, then Dark mode.

### 2. Connect the database

1. Data, Connect your first database, Postgres, Connect Existing Database.
2. Name it `default`, choose environment variable, `PG_DATABASE_URL`, then Connect Database.

### 3. Tables

1. In the `public` schema, New Table `suppliers`: column `id` (from the frequently used columns, it is the primary key), `name` (text) and `city` (text). Add the table.
2. Insert Row: name `Pine Hollow Outfitters`, city `Bend`, leave `id` on default.
3. In the SQL page, paste `sql/01-products.sql`, tick Track this, and click Run.

### 4. Relationships

1. `products`, Relationships: add the suggested one, name it `supplier`.
2. `suppliers`, Relationships: add the other direction, name it `products`.

### 5. Query and change data

1. API, GraphiQL. Build `queries/01-low-stock.graphql` in the Explorer, or paste it.
2. Run `queries/02-restock.graphql`, then `03-restock-count.graphql`, then `04-supplier-counts.graphql`.

### 6. A public role

1. Data, `products`, Permissions. New role `public`, select.
2. Rows: custom check, `stock` greater than (`_gt`) 0.
3. Columns: `sku`, `name`, `category`, `price`, `stock`. Save Permissions.
4. In GraphiQL, add the request header `x-hasura-role` with the value `public`.
5. Run `queries/05-in-stock.graphql` with an extra line `reorder_level`. You get an error. Delete the line and run again. Then untick the header.

### 7. A REST endpoint

1. With `InStock` in the editor, click the REST icon.
2. Name `in-stock`, add a description (this version needs one), path `in-stock`, method GET, Create.
3. Open `http://localhost:8080/api/rest/in-stock` in a new tab.

### 8. Remove

Read `steps/03-remove.sh` first. It deletes the containers and the database.

The console and dev mode are on in this file, for learning. Read the Hasura security docs before you put it on the internet.

## About the files

`sql/01-products.sql` was typed out from the SQL shown in the film. `compose.yaml` and the commands are the ones written for the film. The copy on the recording machine was not saved with the film, so they have not been compared with it.

## Not tested

The SQL was run on PostgreSQL 16 (not 17.12), where the row counts in the answer key matched. `compose.yaml` was only checked with `docker compose config`. Hasura was not started, so the console steps and the queries were not run again.
