# PySpark: Your First Spark Job in JupyterLab, With the Spark UI

Install PySpark on your own computer, run a first Spark job over 20 million order lines in a notebook, and read what it did in the Spark UI. Kettle Ridge is a made-up outdoor gear shop, and all data is made up.

| Folder | What is in it |
|---|---|
| `code/make-data.py` | Makes the order files and the product list |
| `notebooks/kettle-ridge-orders.ipynb` | Every cell from the video, in order, without saved output |
| `answer-key.md` | The numbers you should get |

## What you need

- Java 17 or newer (`java -version`)
- Python 3.11 or newer
- About 3 GB of free disk space for the full data set, and 4 GB of memory for Spark

The video uses PySpark 4.3.0 on Ubuntu 24.04 with Java 17. `pandas<3` is there because PySpark 4.3 does not fully support pandas 3 yet.

## Steps

1. Get the files and go to this folder.

   ```bash
   git clone --depth 1 https://github.com/fru-dev3/frudevplus.git
   cd frudevplus/data-engineering/pyspark/first-job-jupyterlab-spark-ui
   ```

2. Make a virtual environment and install the packages.

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install "pyspark[sql]" "pandas<3" jupyterlab matplotlib
   ```

3. Make the data: 35 monthly CSV files, about 1 GB, and `products.csv`. For a quick try use `python code/make-data.py 200000`.

   ```bash
   python code/make-data.py
   ```

4. Start JupyterLab from this folder, so that the path `data/orders` works.

   ```bash
   cp notebooks/kettle-ridge-orders.ipynb .
   jupyter lab
   ```

5. Open `kettle-ridge-orders.ipynb` and run the cells from top to bottom. After the first cell, open the Spark UI at http://localhost:4040 in a second tab.

## What to look at in the Spark UI

| Tab | What it shows |
|---|---|
| Jobs | Every action made one or more jobs, with the name from `setJobDescription` |
| Stages | Stage 8 of the region job: ten tasks, one per chunk of input |
| SQL / DataFrame | The plan: a broadcast hash join, because the product table has only 48 rows |
| Storage | The cached DataFrame, after the cache cell |

Your stage numbers can differ if you run cells more than once.

## Good to know

- Nothing is computed until an action such as `show`, `count` or `write` asks for a result.
- Cache only what you reuse: it holds memory.
- The Spark UI stops when the session stops, unless you turn on event logging and the history server.
- `write.parquet` makes a folder with part files and a `_SUCCESS` marker, not one file.
