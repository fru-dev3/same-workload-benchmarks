import csv, os, random

random.seed(27)
os.makedirs("staging", exist_ok=True)
products = [("Ridgeline 2 Tent", 349.0), ("Summit Stove", 89.0), ("Trail Headlamp", 39.0),
            ("Basecamp Sleeping Bag", 219.0), ("Fuel Canister", 6.5), ("Switchback Rain Jacket", 179.0)]
stores = ["Boulder", "Bend", "Missoula"]
customers = ["Dana Reyes", "Sam Okafor", "Lee Novak", "Priya Shah", "Tom Berg", "Ana Costa", "Jo Kim", "Max Ortiz"]
n = 5001
for day in ["2026-12-01", "2026-12-02", "2026-12-03"]:
    with open("staging/orders-%s.csv" % day, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["order_id", "order_date", "store", "customer", "product", "qty", "total", "status"])
        for i in range(40):
            name, price = random.choice(products)
            qty = random.randint(1, 4)
            status = random.choices(["shipped", "late", "processing"], [7, 2, 1])[0]
            w.writerow(["KR-%d" % n, day, random.choice(stores), random.choice(customers),
                        name, qty, "%.2f" % (price * qty), status])
            n += 1
print("wrote 3 files, 120 orders, into staging/")
