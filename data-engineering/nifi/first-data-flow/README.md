# Apache NiFi: build your first data flow

Part of [frudevplus](../../../README.md). Get just this project:

```bash
git clone --filter=blob:none --sparse https://github.com/fru-dev3/frudevplus.git
cd frudevplus
git sparse-checkout set data-engineering/nifi/first-data-flow
cd data-engineering/nifi/first-data-flow
```

Companion files for the tutorial "Apache NiFi Tutorial for Beginners: Build Your First Data Flow".

The flow picks up CSV files of shop orders, renames them to end in `.json`, splits them with SQL into late orders and big orders, and writes both as JSON. All data is made up (Kettle Ridge is an invented outdoor gear shop).

## What is in this folder

| File | What it is |
|---|---|
| `compose.yaml` | NiFi 2.13.0, port 8443 on this machine only, `in` and `out` folders shared as `/data/in` and `/data/out` |
| `.env.example` | Where the password goes |
| `make_orders.py` | Writes 120 demo orders into `staging/`, three CSV files |
| `Kettle_Ridge_orders.json` | The finished flow, downloaded from NiFi at the end of the recording (With External Services) |
| `answer-key.md` | The counts you should get |

## Versions in the film

Ubuntu 24.04 with 4 CPU cores and 8 GB of memory, Docker Engine 29.7.0, Docker Compose v5.3.1, `apache/nifi:2.13.0`, Firefox 162.

## Steps, in film order

### 1. Folders and password

```bash
docker --version && docker compose version
mkdir -p in out staging
cp .env.example .env
```

Put your own password of at least 12 characters in `.env`. In the film the password was set with `export NIFI_PASSWORD=...` while the recording was off; both ways work with this compose file. The user name is `kettle-admin`.

### 2. Start NiFi

```bash
docker compose up -d
until curl -sk -o /dev/null https://localhost:8443/nifi/; do sleep 5; done; echo "NiFi is up"
```

### 3. Make the demo data

```bash
python3 make_orders.py
head -4 staging/orders-2026-12-01.csv
```

### 4. Log in

1. Open Firefox at `https://localhost:8443/nifi`.
2. The browser warns about the certificate, because NiFi made its own for this machine. Choose Advanced, then Proceed to localhost.
3. Log in as `kettle-admin` with your password.
4. Dark mode: main menu (top right), Appearance, Dark.

### 5. Add the processors

Drag the Processor icon onto the canvas for each one.

1. **GetFile**. Properties: Input Directory `/data/in`. Keep Source File stays `false`. Apply.
2. **UpdateAttribute**. Add a property with the plus button: name `filename`, value

```text
${filename:substringBeforeLast('.')}.json
```

3. **QueryRecord**. On the Record Reader row, open the menu, Create new service, `CSVReader`, Add. On the Record Writer row, do the same with `JsonRecordSetWriter`.
4. On the Record Reader menu, choose Go to Service (save when NiFi asks). CSVReader already uses Infer Schema in 2.13.0. Enable the reader and the writer.
5. Back to the processor, add two properties. Property `late`:

```sql
SELECT order_id, store, customer, total FROM FLOWFILE WHERE status = 'late'
```

Property `big`:

```sql
SELECT * FROM FLOWFILE WHERE total >= 500
```

6. Apply, open QueryRecord again, and on the Relationships tab tick terminate for `original` and `failure`.
7. **PutFile** (first): Directory `/data/out/late`. Terminate `success` and `failure`.
8. **PutFile** (second): copy and paste the first one, set Directory to `/data/out/big`.

### 6. Connect them

| From | To | Relationship |
|---|---|---|
| GetFile | UpdateAttribute | success |
| UpdateAttribute | QueryRecord | success |
| QueryRecord | PutFile (late) | late |
| QueryRecord | PutFile (big) | big |

### 7. Run it

Start all processors, then:

```bash
cp staging/*.csv in/
```

GetFile looks every 30 seconds, and the numbers on the canvas refresh about every 30 seconds, so wait a little. Then open the files in `out/late` and `out/big`.

### 8. Look inside a queue

Stop the big PutFile and drop the files in again under new names:

```bash
for f in staging/*.csv; do cp "$f" "in/again-$(basename "$f")"; done
```

Right click the queue in front of it, List Queue, then View content from the menu on a row. The queue's View Configuration shows the back pressure limits (10,000 flow files or 1 GB by default). Start the PutFile again and the queue drains.

### 9. Data Provenance

Main menu, Data Provenance. Filter on QueryRecord, open Show Lineage on a FORK event, right click the fork and choose Expand. View details on an event shows its attributes and content.

### 10. Group and keep a copy

Select all five boxes, right click, Group, name it `Kettle Ridge orders`. Right click the group, Download Flow Definition, With External Services.

To use the finished flow from this folder instead of building it, drag Process Group onto an empty canvas and choose `Kettle_Ridge_orders.json` with the upload button in that dialog. Enable the two controller services before you start the processors.

### 11. Stop

```bash
docker compose stop
```

`docker compose down` would remove the container, and the flow with it, because this simple setup does not save NiFi's own folders.

## If something goes wrong

On Linux, if GetFile or PutFile reports a permission error, check that `in/` and `out/` are writable by user id 1000, the user NiFi runs as in the official image.

## Not tested

For this folder we ran `make_orders.py` and checked the counts in the answer key against it, and checked `compose.yaml` with `docker compose config`. NiFi was not started again, so the steps above come from the recording, and importing `Kettle_Ridge_orders.json` was not tried. Windows and macOS were not tried.
