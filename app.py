import os
import uuid
from flask import Flask, render_template_string, request, redirect, url_for

app = Flask(__name__)

TABLE_NAME = os.environ.get("DDB_TABLE", "products")
AWS_REGION = os.environ.get("AWS_REGION", "us-east-1")

# Mode lokal otomatis aktif jika USE_LOCAL_MOCK=true atau belum terhubung ke AWS
LOCAL_PRODUCTS = [
    {"id": "1", "name": "Arabika Gayo Wine", "origin": "Takengon, Aceh Tengah", "weight": "250g", "price": 95000, "stock": 18, "notes": "Fermentasi alami, aroma buah beri & cokelat"},
    {"id": "2", "name": "Arabika Gayo Specialty", "origin": "Bebesen, Takengon", "weight": "250g", "price": 75000, "stock": 30, "notes": "Medium roast, keasaman seimbang & karamel"},
    {"id": "3", "name": "Peaberry Lanang Gayo", "origin": "Lut Tawar, Takengon", "weight": "200g", "price": 110000, "stock": 10, "notes": "Biji tunggal pilihan, body tebal & manis"},
]

table = None
if os.environ.get("USE_LOCAL_MOCK", "false").lower() != "true":
    try:
        import boto3
        dynamodb = boto3.resource("dynamodb", region_name=AWS_REGION)
        table = dynamodb.Table(TABLE_NAME)
    except Exception:
        table = None

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Katalog Kopi Takengon — UMKM Gayo</title>
  <style>
    body { font-family: system-ui, sans-serif; background: #f6f3ee; color: #2b2118; margin: 0; padding: 24px; }
    .container { max-width: 960px; margin: 0 auto; }
    header { background: #3b2618; color: #fff; padding: 24px; border-radius: 12px; margin-bottom: 24px; }
    header h1 { margin: 0 0 6px; font-size: 1.6rem; }
    .badge { display: inline-block; background: #c58940; color: #fff; font-size: 0.78rem; padding: 4px 10px; border-radius: 999px; margin-top: 8px; }
    .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 16px; margin-bottom: 32px; }
    .card { background: #fff; border-radius: 10px; padding: 18px; box-shadow: 0 2px 8px rgba(0,0,0,0.06); }
    .card h3 { margin: 0 0 6px; color: #3b2618; }
    .price { font-size: 1.15rem; font-weight: 700; color: #8c4a1c; margin: 8px 0; }
    .meta { font-size: 0.85rem; color: #6b5b4d; }
    .form-box { background: #fff; padding: 20px; border-radius: 10px; box-shadow: 0 2px 8px rgba(0,0,0,0.06); }
    input, button { padding: 10px; margin: 6px 4px 6px 0; border-radius: 6px; border: 1px solid #d4c8be; }
    button { background: #3b2618; color: #fff; border: none; cursor: pointer; font-weight: 600; padding: 10px 18px; }
    button:hover { background: #5a3a24; }
  </style>
</head>
<body>
  <div class="container">
    <header>
      <h1>Katalog Produk UMKM Kopi Takengon</h1>
      <p style="margin:0; opacity:0.9;">Kopi Arabika Gayo Asli Dataran Tinggi Aceh Tengah</p>
      <span class="badge">Sumber Data: {{ data_source }}</span>
    </header>

    <div class="grid">
      {% for p in products %}
      <div class="card">
        <h3>{{ p.name }}</h3>
        <div class="meta">{{ p.origin }} · {{ p.weight }} · Stok: {{ p.stock }}</div>
        <div class="price">Rp {{ "{:,}".format(p.price | int).replace(",", ".") }}</div>
        <p style="margin:0; font-size:0.9rem;">{{ p.notes }}</p>
      </div>
      {% endfor %}
    </div>

    <div class="form-box">
      <h3 style="margin-top:0;">Tambah Produk Kopi Baru (Live Demo)</h3>
      <form method="POST" action="/add">
        <input type="text" name="name" placeholder="Nama Produk (mis. Gayo Honey)" required>
        <input type="text" name="origin" placeholder="Asal (mis. Takengon)" required>
        <input type="text" name="weight" placeholder="Berat (mis. 250g)" required>
        <input type="number" name="price" placeholder="Harga (Rp)" required>
        <input type="number" name="stock" placeholder="Stok" required>
        <input type="text" name="notes" placeholder="Catatan rasa" required>
        <button type="submit">Simpan Produk</button>
      </form>
    </div>
  </div>
</body>
</html>
"""

@app.route("/")
def index():
    if table is not None:
        resp = table.scan()
        products = resp.get("Items", [])
        source = f"Amazon DynamoDB ({AWS_REGION})"
    else:
        products = LOCAL_PRODUCTS
        source = "Preview Lokal (Mock)"
    return render_template_string(HTML_TEMPLATE, products=products, data_source=source)

@app.route("/add", methods=["POST"])
def add_product():
    item = {
        "id": str(uuid.uuid4()),
        "name": request.form["name"],
        "origin": request.form["origin"],
        "weight": request.form["weight"],
        "price": int(request.form["price"]),
        "stock": int(request.form["stock"]),
        "notes": request.form["notes"],
    }
    if table is not None:
        table.put_item(Item=item)
    else:
        LOCAL_PRODUCTS.append(item)
    return redirect(url_for("index"))

@app.route("/health")
def health():
    return {"status": "ok"}, 200

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)
