# Dokumentasi Program Vector Store Qdrant - Universitas Dinamika

## Daftar Isi

1. [Pendahuluan](#pendahuluan)
2. [Struktur Proyek](#struktur-proyek)
3. [Instalasi](#instalasi)
4. [Arsitektur Sistem](#arsitektur-sistem)
5. [Modul dan Fungsi](#modul-dan-fungsi)
6. [Penggunaan](#penggunaan)
7. [ Contoh Data Dokumen](#contoh-data-dokumen)
8. [API Qdrant](#api-qdrant)
9. [Catatan](#catatan)

---

## Pendahuluan

Program ini adalah sistem vector store berbasis **Qdrant** untuk menyimpan dan mencari embeddings dari dokumen PDF dan gambar. Sistem ini dirancang untuk kebutuhan chatbot atau sistem pencarian cerdas di Universitas Dinamika.

**Fitur Utama:**
- Ekstraksi teks dari PDF per halaman
- Generate text embedding menggunakan Sentence Transformers
- Generate image embedding menggunakan CLIP
- Penyimpanan ke Qdrant vector database
- Metadata management (menu, submenu, filename, page number)

---

## Struktur Proyek

```
project_use_qdrant/
├── main.py                           # File utama (placeholder)
├── embed_file.py                    # PDF ingestion ke Qdrant
├── embed_text.py                   # Contoh text embedding sederhana
├── embed_images.py                # Image ingestion ke Qdrant
├── requirements.txt               # Dependencies Python
├── vectorstore/
│   ├── __pycache__/
│   ├── embeddings.py              # Text embedding (all-MiniLM-L6-v2)
│   └── embeddings_img.py          # Image embedding (clip-ViT-B-32)
├── documents/                     # Folder dokumen PDF
│   ├── admisi/
│   │   ├── mahasiswa_baru/
│   │   ├── rpl/
│   │   └── sekolah_kerjasama/
│   ├── biaya_kuliah/
│   ├── fakultas/
│   │   ├── all/
│   │   ├── fti/
│   │   ├── feb/
│   │   └── fdik/
│   └── tentang_kami/
│       ├── fasilitas/
│       ├── struktural/
│       └── tentang_universitas/
└── images/                       # Folder gambar
```

---

## Instalasi

### 1. Buat Virtual Environment (Opsional)

```bash
python -m venv venv
```

### 2. Activate Environment

**Windows (PowerShell):**
```powershell
.\venv\Scripts\Activate.ps1
```

**Windows (CMD):**
```cmd
venv\Scripts\activate.bat
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Dependencies

| Package | Versi | Deskripsi |
|---------|-------|-----------|
| qdrant-client | - | Python client untuk Qdrant |
| sentence-transformers | - | Model untuk generate embeddings |
| pydantic | - | Data validation |
| pyPDF2 | - | Ekstraksi teks dari PDF |
| Pillow | - | Pemrosesan gambar |

---

## Arsitektur Sistem

### Alur Kerja Sistem

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│   File PDF/IMG   │────>│  Ekstraksi Teks  │────>│  Generate       │
│   (Input)       │     │  atau Gambar     │     │  Embedding      │
└─────────────────┘     └──────────────────┘     └─────────────────┘
                                                       │
                                                       v
                        ┌──────────────────┐     ┌─────────────────┐
                        │  Qdrant Server  │<────│  Upsert Data    │
                        │  (:14533)       │     │  (with Payload) │
                        └──────────────────┘     └─────────────────┘
```

### Model Embedding

| Jenis | Model | Dimensi | Keterangan |
|-------|-------|--------|-----------|
| Teks | `all-MiniLM-L6-v2` | 384 | SentenceTransformer umum |
| Gambar | `clip-ViT-B-32` | 512 | CLIP vision model |

### Konfigurasi Qdrant

- **Host:** `http://diai.dinamika.ac.id`
- **Port:** `14533`
- **Distance:** Cosine Similarity
- **Vector Size:** 384 (teks), 512 (gambar)

---

## Modul dan Fungsi

### 1. `vectorstore/embeddings.py`

Text embedding menggunakan SentenceTransformer.

```python
from vectorstore.embeddings import get_embedding

# Contoh penggunaan
vector = get_embedding("Fasilitas Universitas Dinamika")
# Return: list dengan 384 dimensi
```

**Fungsi:**
| Nama | Input | Output | Deskripsi |
|------|-------|--------|-----------|
| `get_embedding(text)` | `str` | `list[float]` | Generate embedding dari teks |

---

### 2. `vectorstore/embeddings_img.py`

Image embedding menggunakan CLIP ViT-B/32.

```python
from vectorstore.embeddings_img import get_image_embedding

# Contoh penggunaan
vector = get_image_embedding("images/promo.jpg")
# Return: list dengan 512 dimensi
```

**Fungsi:**
| Nama | Input | Output | Deskripsi |
|------|-------|--------|-----------|
| `get_image_embedding(image_path)` | `str` (path) | `list[float]` | Generate embedding dari gambar |

---

### 3. `embed_file.py`

Modul utama untuk PDF ingestion ke Qdrant.

**Variabel:**
```python
client = QdrantClient("http://diai.dinamika.ac.id:14533")
collection_name = "collection_dinamika_biaya_kuliah"
```

**Fungsi:**
| Nama | Input | Output | Deskripsi |
|------|-------|--------|-----------|
| `generate_unique_id(text, filename, page_num, file_stats)` | `str, str, int, os.stat_result` | `str` (MD5 hash) | Membuat ID unik yang konsisten |
| `ingest_pdf(file_path)` | `str` | `None` | Proses satu file PDF |
| `process_folder_pdf(folder_path, menu, submenu)` | `str, str, str` | `None` | Proses semua PDF di folder |
| `ingest_recursive_pdf(root_folder, menu)` | `str, str` | `None` | Proses PDF secara rekursif |

**Payload Metadata:**
```python
payload = {
    "menu": str,           # Kategori menu
    "submenu": str,        # Subkategori
    "filename": str,      # Nama file PDF
    "path": str,          # Path lengkap file
    "page": int,          # Nomor halaman
    "text": str           # Tekssnippet (max 1000 char)
}
```

---

### 4. `embed_images.py`

Modul untuk image ingestion ke Qdrant.

**Fungsi:**
| Nama | Input | Output | Deskripsi |
|------|-------|--------|-----------|
| `ingest_images(image_folder)` | `str` | `None` | Proses semua gambar di folder |
| `ingest_single_image(img_path)` | `str` | `None` | Proses satu gambar |

**Payload Metadata:**
```python
payload = {
    "filename": str,  # Nama file gambar
    "path": str      # Path lengkap file
}
```

---

## Penggunaan

### 1. Menjalankan PDF Ingestion

```python
# Dari embed_file.py

# Cara 1: Satu file PDF
ingest_pdf("path/to/file.pdf", menu="admisi", submenu="biaya")

# Cara 2: Folder PDF
process_folder_pdf("documents/biaya_kuliah", menu="admisi", submenu="biaya_perkuliahan_reguler")

# Cara 3: Rekursif (semua subfolder)
ingest_recursive_pdf("documents/biaya_kuliah", menu="biaya_kuliah")
```

**Di embed_file.py baris 168:**
```python
ingest_recursive_pdf("documents/biaya_kuliah", menu="biaya_kuliah")
```

### 2. Menjalankan Image Ingestion

```python
# Dari embed_images.py

# Folder gambar
ingest_images("images")

# Atau satu gambar
ingest_single_image("images/promo.jpg")
```

**Di embed_images.py baris 69:**
```python
ingest_images("images")
```

---

## Contoh Data Dokumen

### Folder `documents/`

| Kategori | Subfolder | File |
|----------|----------|------|
| Admisi | mahasiswa_ baru | Persyaratan Pendaftaran.pdf, Prosedur Pendaftaran.pdf |
| Admisi | rpl | Rekognisi Pembelajaran Lampau.pdf, Persyaratan Dokumen..., Biaya... |
| Admisi | sekolah_kerjasama | Daftar Perusahaan Mitra.pdf, List-Sekolah-Kerjasama-2025... |
| Biaya Kuliah | - | Biaya_Perkuliahan_di_Universitas_Dinamika.pdf |
| Fakultas | fti | S1 PTI, S1 Teknik Komputer, S1 SI |
| Fakultas | feb | S1 Akuntansi Digital, S1 Manajemen Bisnis, S2 Bisnis Digital |
| Fakultas | fdik | S1 DKV, D4 Produksi Film dan TV |
| Tentang Kami | fasilitas | Perpustakaan, Laboratorium, Kantin, Parkir... |
| Tentang Kami | struktural | Pimpinan Universitas, Dekan, Kepala Program Studi... |
| Tentang Kami | tentang_universitas | Sejarah, Visi Misi, Moto dan Maskot... |

### Folder `images/`

| Nama File | Tipe |
|----------|------|
| Promo_Kuliah_S1.jpg | Banner |
| S2_Bisnis_Digital_Promo.jpg | Banner |
| S1_PTI.jpeg | Banner |
| rpl.jpg | Info |
| beasiswa.jpg | Info |
| kuliah_malam.jpg | Info |
| Alur-Penerimaan-Mahasiswa-Internasional...jpg | Alur |

---

## API Qdrant

### Endpoint

```
http://diai.dinamika.ac.id:14533
```

### Collection yang Tersedia

| Nama Collection | Deskripsi |
|-----------------|------------|
| `collection_dinamika_biaya_kuliah` | Koleksi biaya kuliah |
| `text_collection_dinamika` | Koleksi teks umum |
| `img_collection_dinamika` | Koleksi gambar |

### Contoh Query

```python
from qdrant_client import QdrantClient

client = QdrantClient("http://diai.dinamika.ac.id:14533")

# Search
results = client.search(
    collection_name="collection_dinamika_biaya_kuliah",
    query_vector=get_embedding("biaya kuliah"),
    limit=5
)

for result in results:
    print(result.payload)
```

---

## Catatan

1. **Ukuran Teks Maksimum:** 1000 karakter per chunk (text_snippet di payload)
2. **ID Uniqueness:** Menggunakan MD5 hash dari filename + page + file size + teks (500 char pertama)
3. **Pembersihan Teks:** Karakter surrogates dibersihkan dengan `encode("utf-8", "ignore").decode("utf-8")`
4. **Skip Halaman Kosong:** Halaman dengan teks < 10 karakter akan dilewati
5. **Batch Upsert:** Semua point sekali insert untuk efisiensi

---

## Lisensi

Project ini digunakan untuk kebutuhan internal Universitas Dinamika.

---

*Generated: April 2026*