# Build an internal stock app with ToolJet

Part of [frudevplus](../../../README.md). Get just this project:

```bash
git clone --depth 1 https://github.com/fru-dev3/frudevplus.git
cd frudevplus/apps-and-tools/tooljet/internal-stock-app
```

Companion files for the tutorial "ToolJet Tutorial: Build an Internal App on Your Own Server".

Kettle Ridge is a made-up company and all data is made up.

## What is in this folder

- `steps/01-install.sh`: the install commands from the film. `02-check.sh`: the ready check. `03-remove.sh`: removes everything.
- `data/kettle-ridge-inventory.csv`: the 16 rows you upload.
- `code/stockByCategory.js`: the JavaScript query behind the chart.
- `answer-key.md`: what you should see, to check your own app.

## Versions in the film

- ToolJet Community Edition 4.0.18 LTS (`tooljet/tooljet-ce:v4.0.18-lts`)
- `postgres:13.23` and `postgrest/postgrest:v12.0.2`
- Docker 29.7.0, Docker Compose v5.3.1
- Ubuntu 24.04, 4 CPU cores, 8 GB memory, Firefox

ToolJet's own compose file uses Postgres 13, which is out of support since November 2025. It is fine for learning. For a real server, follow ToolJet's upgrade notes.

## Steps in film order

### 1. Install

1. Install Docker with the compose plugin: https://docs.docker.com/engine/install/ubuntu/
2. Run the lines of `steps/01-install.sh`. The film takes the three files from ToolJet's source code at the 4.0.18 tag.
3. Run `steps/02-check.sh`. You want three containers up and the line "Nest application successfully started".

On a small machine the first start can time out while ToolJet sets up its database. See "Missing from this folder" below.

### 2. First run

1. Open `http://localhost`, create the admin account and name the workspace `Kettle Ridge`.
2. Switch to dark mode with the moon icon in the left sidebar.

### 3. Your data

1. Database, Create new table, name `inventory`. ToolJet adds the `id` column.
2. Add `sku`, `name`, `category`, `warehouse` as varchar, `on_hand` and `reorder_point` as int, `unit_price` as float.
3. Create, then Add new data, Bulk upload data, and pick `data/kettle-ridge-inventory.csv`.

### 4. The app, a query and a table

1. Apps, Create an app, name it `Stock Desk`. In the global settings set the app mode to Dark.
2. Add a query, ToolJet Database, name `getInventory`, table `inventory`, operation List rows. Turn on running it when the app loads, then Run.
3. Drag a Table onto the canvas, name it `inventoryTable`, and set its data to:

```
{{queries.getInventory.data}}
```

### 5. Show low stock

1. Switch the components panel to the classic ToolJet UI pack and drag Statistics next to the table. Label `Low stock`, hide the secondary value, and use this value:

```
{{queries.getInventory.data.filter(r => r.on_hand < r.reorder_point).length}}
```

2. Replace the Rocket table with the classic Table, with the same name and data.
3. Open the `on_hand` column and set its text color to:

```
{{cellValue < rowData.reorder_point ? '#ff6b6b' : ''}}
```

4. Put the table on the left and the counter on the right, and drag the column headers into the order you like.

### 6. A chart

1. Add a query, Run JavaScript code, name `stockByCategory`, with the code in `code/stockByCategory.js`.
2. In `getInventory`, add an event: on query success, run `stockByCategory`.
3. Drag a Chart under the counter. Title `Stock by category`, type bar, data:

```
{{queries.stockByCategory.data}}
```

### 7. The Restock button

1. Drag a Number Input under the table, name `restockQty`, label `Quantity`, no decimal places.
2. Add a Button labelled `Log restock`.
3. Add a query, ToolJet Database, `inventory`, Update rows, name `logRestock`.
4. Filter: `id` equals

```
{{components.inventoryTable.selectedRow.id}}
```

5. Column `on_hand`:

```
{{components.inventoryTable.selectedRow.on_hand + components.restockQty.value}}
```

6. Events of the query, on success: run `getInventory`, and show a success alert `Restock saved`.
7. Events of the button, On click: run query `logRestock`.

### 8. Try it, preview, remove

1. On page two of the table click Sleeping Pad Lite, type 12, Log restock. Compare with `answer-key.md`.
2. Click Preview to see the app without the editor.
3. To remove everything, read `steps/03-remove.sh` first. It deletes the data.

## Missing from this folder

The machine used in the film needed an extra `docker-compose.override.yaml` with longer database connection timeouts for its first start. It mounted three changed ToolJet server files. Those files were not saved with the film, so they are not here. If your first start times out, raise the database connection timeout or use a faster machine.

## Not tested

For this folder, the downloads, the file edits and `internal.sh` were run in an empty folder (on macOS, not Ubuntu). ToolJet itself was not started and the app was not rebuilt. Not covered in the film: AI features, workflows, paid features, backups and upgrades.
