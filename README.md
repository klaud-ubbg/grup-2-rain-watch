[README.md](https://github.com/user-attachments/files/36837516/README.md)
# Katalog Produk UMKM Kopi Takengon

Final Project Cloud Computing — **Kelompok 2 (Kelas ILKOM REG-01)**  
Dosen Pengampu: Aji Teguh, S.T., M.Sc.  
Universitas Bina Bangsa Getsempena (UBBG)

## Deskripsi Proyek
Aplikasi web katalog produk online untuk UMKM kopi di Takengon, Aceh Tengah. Aplikasi dikemas dalam container Docker agar mudah di-deploy secara *serverless* dan terhubung ke database NoSQL terkelola tanpa menyimpan *password*, *API key*, atau *access key* di dalam kode.

## Pilar Cloud yang Diterapkan
1. **Compute & Containers:** Docker, Amazon ECR, dan AWS App Runner (URL publik HTTPS)
2. **Storage & Database:** Amazon DynamoDB (tabel `products`)
3. **Security & IAM:** IAM *least privilege* (user terpisah untuk tiap anggota, MFA akun utama) dan IAM Role khusus App Runner tanpa *secret* di repository

## Struktur Repository
```text
takengon-coffee-catalog/
├── app.py              # Aplikasi web Python Flask + koneksi DynamoDB / fallback lokal
├── requirements.txt    # Daftar dependensi Python (flask, boto3, gunicorn)
├── Dockerfile          # Konfigurasi image container (port 8080)
├── .gitignore          # Mengecualikan file cache & secret lokal
└── README.md           # Panduan setup & deploy
```

## Menjalankan secara Lokal (Preview)
Pastikan Python 3.10+ sudah terpasang, lalu jalankan:

```bash
pip install flask boto3
USE_LOCAL_MOCK=true python app.py
```

Buka browser ke `http://localhost:8080`. Pada mode `USE_LOCAL_MOCK=true`, aplikasi menampilkan data contoh produk kopi tanpa memerlukan koneksi ke cloud.

## Panduan Deploy ke AWS (`us-east-1`)

### 1. Persiapan Awal & Kontrol Biaya
- Buat budget alert di **AWS Budgets** (*Zero spend budget* atau batas US$50) sebelum membuat resource.
- Aktifkan MFA pada akun utama (*root*) dan buat **IAM User** terpisah untuk tiap anggota kelompok (*least privilege*).

### 2. Buat Tabel DynamoDB
- Buka **DynamoDB → Tables → Create table**
- Table name: `products`
- Partition key: `id` (`String`)

### 3. Build & Push Image Docker ke Amazon ECR
Jalankan di **AWS CloudShell** (region `us-east-1`) setelah mengunggah `app.py`, `requirements.txt`, dan `Dockerfile`:

```bash
AWS_REGION="us-east-1"
REPO_NAME="takengon-coffee-catalog"
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)

aws ecr create-repository --repository-name $REPO_NAME --region $AWS_REGION
aws ecr get-login-password --region $AWS_REGION | \
  docker login --username AWS --password-stdin ${ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com

docker build -t $REPO_NAME:v1 .
docker tag $REPO_NAME:v1 ${ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com/$REPO_NAME:v1
docker push ${ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com/$REPO_NAME:v1
```

### 4. Buat IAM Role & Deploy ke AWS App Runner
1. Di **IAM → Roles**, buat role `AppRunnerDynamoDBRole` dengan izin minimal (`dynamodb:Scan`, `dynamodb:PutItem`) hanya ke tabel `products`.
2. Di **AWS App Runner → Create service**:
   - Source: **Amazon ECR** (`takengon-coffee-catalog:v1`)
   - Port: `8080`
   - Instance role: `AppRunnerDynamoDBRole`
   - Environment variables: `DDB_TABLE=products` dan `AWS_REGION=us-east-1`
3. Setelah status menjadi **Running**, buka URL publik HTTPS yang dihasilkan App Runner.

## Catatan Keamanan & Kebersihan Biaya
- **Tidak ada credential** (`.env`, *access key*, password, atau JSON key) yang disimpan di repository ini.
- Seluruh layanan (App Runner, ECR, dan DynamoDB) wajib dihapus setelah presentasi/penilaian selesai.

## Anggota Kelompok 2
- [Zulfitra] — NIM [25210047]
- [Haikal] — NIM [25210061]
- [Rayhan] — NIM [25210073]

