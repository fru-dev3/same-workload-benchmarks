# JMeter: load test your first API

Part of [frudevplus](../../../README.md). Get just this project:

```bash
git clone --depth 1 https://github.com/fru-dev3/frudevplus.git
cd frudevplus/apps-and-tools/jmeter/first-load-test
```

Companion files for the tutorial "Apache JMeter Tutorial for Beginners: Load Test Your First API". Kettle Ridge is a made-up company and all data is made up.

Only load test systems you own or have written permission to test.

## What is in this folder

- `code/KettleApi.java`: the small demo API. It listens on `127.0.0.1:8080` only, with 4 worker threads and about 25 ms of work per request.
- `data/products.csv`: six made-up products and quantities.
- `configs/kettle-load.jmx`: the finished test plan.
- `answer-key.md`: what each check should show, and the load numbers measured in the film.

## Versions in the film

Windows, Eclipse Temurin JDK 21.0.13.1, Apache JMeter 5.6.3. Commands are PowerShell.

## Steps, in film order

### 1. Set up one working folder

1. Install a Temurin 21 JDK from [adoptium.net](https://adoptium.net/temurin/releases/). `java -version` should show 21.
2. Make the folder `C:\demo\fdp-jmeter` and copy `KettleApi.java`, `products.csv` and `kettle-load.jmx` into it. The test plan reads the CSV file from that exact path. If you use another folder, change Filename in the CSV Data Set Config.
3. Download the JMeter zip into the same folder, check it and unzip it. No installer and no account.

```powershell
cd C:\demo\fdp-jmeter
curl.exe -LO https://archive.apache.org/dist/jmeter/binaries/apache-jmeter-5.6.3.zip
(Get-FileHash .\apache-jmeter-5.6.3.zip -Algorithm SHA512).Hash.ToLower()
Expand-Archive .\apache-jmeter-5.6.3.zip -DestinationPath .
```

The hash must be:

```text
387fadca903ee0aa30e3f2115fdfedb3898b102e6b9fe7cc3942703094bd2e65b235df2b0c6d0d3248e74c9a7950a36e42625fd74425368342c12e40b0163076
```

### 2. Look at the files and start the API

```powershell
Get-Content .\products.csv
Select-String .\KettleApi.java -Pattern "ThreadPool|sleep|8080"
java KettleApi.java
```

Leave it running. In a second terminal:

```powershell
curl.exe -s http://127.0.0.1:8080/products
```

Six products come back.

### 3. Start JMeter

```powershell
cd C:\demo\fdp-jmeter
.\apache-jmeter-5.6.3\bin\jmeter.bat
```

Build and debug in the window. Run the real load from the command line. To skip the building, open `kettle-load.jmx` and go to step 10.

Almost everything below is added by right clicking in the tree and choosing Add.

### 4. First request

1. Rename the Test Plan to `Kettle Ridge shop API`.
2. Add a Thread Group named `Shoppers`: 1 user, ramp-up 1 second, loop count 6 while debugging.
3. Add HTTP Request Defaults: protocol `http`, server `127.0.0.1`, port `8080`. Use the IP address, not `localhost`.
4. Add an HTTP Request named `Get product`: method GET, path `/products/EMBER-2`. Leave server and port blank.
5. Add a View Results Tree listener.
6. Save as `kettle-load.jmx` and press Start. All six results are green.

### 5. Data from the CSV file

1. Add a CSV Data Set Config named `Products`: Filename `C:\demo\fdp-jmeter\products.csv`, Variable Names `product_id,qty`.
2. Change the path of `Get product` to `/products/${product_id}` and press Start.
3. Row one is a red 404: JMeter read the header line as data.
4. Set Ignore first line to `True`, press Clear All and run again. All green, a different product each time.

### 6. Place an order

1. Add a second HTTP Request named `Place order`: method POST, path `/orders`.
2. In Body Data:

```json
{"product_id":"${product_id}","qty":${qty}}
```

3. Right click `Place order`, add an HTTP Header Manager with `Content-Type` = `application/json`.
4. Run. Every order returns 201 Created with a new order id.

### 7. Correlation

1. Under `Place order`, add a JSON Extractor: variable name `order_id`, JSON path `$.order_id`, match number `1`, default `NOT_FOUND`.
2. Add a third HTTP Request named `Check order`: method GET, path `/orders/${order_id}`.
3. Run. `Check order` is green and uses the id from the response before it.

### 8. Assertion

1. Under `Get product`, add a Response Assertion: field Text Response, rule Substring, pattern:

```text
"id":"${product_id}"
```

2. Add an extra `x` at the end of the pattern and run: the status is still 200, but the sample is an error.
3. Remove the `x` and run again.

### 9. Think time and summary

1. Add a Constant Timer of `100` milliseconds.
2. Add a Summary Report and run. One user passes with zero errors.

### 10. Get ready for the load runs

In the `Shoppers` Thread Group:

- Number of Threads: `${__P(users,1)}`
- Ramp-up period: `10`
- Loop Count: Infinite
- Specify Thread lifetime: ticked
- Duration: `${__P(duration,60)}`

Right click View Results Tree and Summary Report and disable both. Save, then close JMeter.

### 11. 10 users, then 50

Each run takes one minute. The report folder must be new.

```powershell
.\apache-jmeter-5.6.3\bin\jmeter.bat -n -t kettle-load.jmx -Jusers=10 -l run-10-users.jtl -e -o report-10-users
```

Open `report-10-users\index.html`. Before the next run, predict: 4 workers at 25 ms each is about 160 requests per second at most.

```powershell
.\apache-jmeter-5.6.3\bin\jmeter.bat -n -t kettle-load.jmx -Jusers=50 -l run-50-users.jtl -e -o report-50-users
```

Open `report-50-users\index.html` and compare. See `answer-key.md`.

JMeter and the API share one machine here. For real capacity numbers, run JMeter from a separate computer.

### 12. Stop the API

Press Ctrl+C in the API terminal. `curl.exe` can no longer connect.

## Use this plan on your own API

Change four things: the server name and port in HTTP Request Defaults, the paths, the CSV file and the assertion.

## Links

- JMeter: [jmeter.apache.org](https://jmeter.apache.org/)
- Java: [adoptium.net](https://adoptium.net/temurin/releases/)
