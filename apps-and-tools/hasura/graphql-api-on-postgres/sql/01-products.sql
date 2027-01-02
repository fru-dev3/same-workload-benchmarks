INSERT INTO suppliers (name, city) VALUES
  ('Granite Peak Supply', 'Boulder'),
  ('Lakeshore Textiles', 'Duluth');

CREATE TABLE products (
  id serial PRIMARY KEY,
  sku text NOT NULL UNIQUE,
  name text NOT NULL,
  category text NOT NULL,
  price numeric(8,2) NOT NULL,
  stock integer NOT NULL DEFAULT 0,
  reorder_level integer NOT NULL DEFAULT 5,
  needs_restock boolean GENERATED ALWAYS AS (stock < reorder_level) STORED,
  supplier_id integer NOT NULL REFERENCES suppliers(id)
);

INSERT INTO products (sku, name, category, price, stock, reorder_level, supplier_id) VALUES
  ('KR-101', 'Trail Kettle 1L', 'Cookware', 34.00, 18, 10, 1),
  ('KR-102', 'Camp Skillet 10in', 'Cookware', 29.00, 4, 8, 1),
  ('KR-103', 'Titanium Spork', 'Cookware', 9.00, 0, 15, 1),
  ('KR-201', 'Ridge Tent 2P', 'Shelter', 249.00, 6, 5, 2),
  ('KR-202', 'Ultralight Tarp', 'Shelter', 89.00, 2, 6, 2),
  ('KR-203', 'Trekking Poles (pair)', 'Hiking', 79.00, 11, 6, 2),
  ('KR-301', 'Down Sleeping Bag 20F', 'Sleep', 199.00, 3, 4, 3),
  ('KR-302', 'Foam Sleeping Pad', 'Sleep', 39.00, 25, 10, 3),
  ('KR-303', 'Camp Pillow', 'Sleep', 24.00, 0, 8, 3),
  ('KR-401', 'Headlamp 400lm', 'Lighting', 45.00, 14, 10, 1),
  ('KR-402', 'Lantern 600lm', 'Lighting', 59.00, 7, 6, 1),
  ('KR-501', 'Water Filter 1L', 'Water', 49.00, 9, 12, 2);
