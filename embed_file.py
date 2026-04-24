import PyPDF2
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from vectorstore.embeddings import get_embedding
import os
import uuid
import hashlib

# Gunakan ":memory:" untuk pengujian cepat
client = QdrantClient("http://diai.dinamika.ac.id:14533")
collection_name = "collection_dinamika_biaya_kuliah"
# Membuat Collection (seperti tabel di SQL)
# Pastikan 'size' sesuai dengan dimensi model embedding Anda (384 untuk MiniLM)
# 1. Cek apakah koleksi sudah ada
if not client.collection_exists(collection_name):
    client.create_collection(
        collection_name=collection_name,
        vectors_config=VectorParams(size=384, distance=Distance.COSINE),
    )

def generate_unique_id(text, filename, page_num, file_stats):
    """Membuat ID unik yang konsisten berdasarkan isi teks dan metadata."""
    # Menggabungkan nama file, nomor halaman, dan isi teks
    # Ini memastikan jika file yang sama diproses lagi, ID-nya akan tetap sama
    identity_string = f"{filename}-{page_num}-{file_stats.st_size}-{text[:500]}"
    return hashlib.md5(identity_string.encode('utf-8')).hexdigest()

def ingest_pdf(file_path):
    points = []
    
    # 2. Membaca File PDF
    with open(file_path, 'rb') as f:
        reader = PyPDF2.PdfReader(f)
        
        # Iterasi setiap halaman
        for page_num, page in enumerate(reader.pages):
            text = page.extract_text()
            
            if not text.strip(): # Skip jika halaman kosong/berisi gambar saja
                continue
            
            file_stats = os.stat(file_path)
            point_id = generate_unique_id(text, filename, i + 1, file_stats)
            # 3. Embedding & Penyiapan Data
            # Kita anggap 1 halaman = 1 chunk (bisa dibagi lagi jika terlalu panjang)
            vector = get_embedding(text)
            
            points.append(
                PointStruct(
                    id=point_id, 
                    vector=vector, 
                    payload={
                        "menu" : menu,
                        "submenu" : submenu,
                        "filename": filename,
                        "page": page_num + 1,
                        "text_snippet": text[:1000] # Simpan teks untuk referensi
                    }
                )
            )

    # 4. Masukkan ke Qdrant
    client.upsert(collection_name=collection_name, points=points)
    print(f"Berhasil mengimpor {len(points)} halaman dari {file_path}")


def process_folder_pdf(folder_path, menu, submenu):
    all_points = []
    point_id_counter = 1
    
    # 2. Iterasi semua file di folder
    for filename in os.listdir(folder_path):
        if filename.lower().endswith(".pdf"):
            file_path = os.path.join(folder_path, filename)
            print(f"Memproses: {filename}...")
            
            try:
                # 3. Ekstrak Teks per Halaman
                with open(file_path, 'rb') as f:
                    reader = PyPDF2.PdfReader(f)
                    for page_num, page in enumerate(reader.pages):
                        text = page.extract_text()
                        if not text or len(text.strip()) < 10:
                            continue
                            
                        file_stats = os.stat(file_path)
                        point_id = generate_unique_id(text, filename, page_num + 1, file_stats)

                        clean_text = text.encode("utf-8", "ignore").decode("utf-8")
                        # Generate Embedding
                        vector = get_embedding(clean_text)
                        
                        # Simpan metadata agar tahu teks ini dari file mana
                        all_points.append(
                            PointStruct(
                                id=point_id,
                                vector=vector,
                                payload={
                                    "menu" : menu,
                                    "submenu" : submenu,
                                    "filename": filename,
                                    "page": page_num + 1,
                                    "text_snippet": text[:1000] # Simpan teks untuk referensi
                                }
                            )
                        )
                        # point_id_counter += 1
            except Exception as e:
                print(f"Gagal memproses {filename}: {e}")

    # 4. Upsert sekaligus (Batch) agar lebih cepat
    if all_points:
        client.upsert(collection_name=collection_name, points=all_points)
        print(f"\nSelesai! Berhasil memasukkan {len(all_points)} potongan teks dari folder.")


def ingest_recursive_pdf(root_folder, menu):
    all_points = []
    
    # Menelusuri folder dan sub-folder
    for root, dirs, files in os.walk(root_folder):
        for filename in files:
            if filename.lower().endswith(".pdf"):
                file_path = os.path.join(root, filename)
                print(f"Sedang memproses: {root.split(os.sep)[-1]} - {filename}...")
                
                try:
                    with open(file_path, 'rb') as f:
                        reader = PyPDF2.PdfReader(f)
                        
                        for i, page in enumerate(reader.pages):
                            raw_text = page.extract_text()
                            if not raw_text:
                                continue
                            
                            # --- SOLUSI ERROR ENCODING ---
                            # Membersihkan karakter yang tidak valid (surrogates)
                            clean_text = raw_text.encode("utf-8", "ignore").decode("utf-8")
                            file_stats = os.stat(file_path)
                            point_id = generate_unique_id(raw_text, filename, i + 1, file_stats)
                            # Generate Embedding
                            vector = get_embedding(clean_text)
                            
                            all_points.append(
                                PointStruct(
                                    id=point_id,
                                    vector=vector,
                                    payload={
                                        "menu" : menu,
                                        "submenu" : root.split(os.sep)[-1], # Nama folder sebagai submenu
                                        "filename": filename,
                                        "path": file_path,
                                        "page": i + 1,
                                        "text": clean_text[:1000]
                                    }
                                )
                            )
                except Exception as e:
                    print(f"Gagal memproses file {filename}: {e}")

    # Kirim ke Qdrant dalam satu batch
    if all_points:
        client.upsert(collection_name=collection_name, points=all_points)
        print(f"\nSelesai! Berhasil memasukkan {len(all_points)} potongan teks.")
# Jalankan
# ingest_pdf("Biaya_Perkuliahan_di_Universitas_Dinamika.pdf", menu="admisi", submenu="biaya_perkuliahan_reguler")
# process_folder_pdf("documents/biaya_kuliah", menu="admisi", submenu="biaya_perkuliahan_reguler")
ingest_recursive_pdf("documents/biaya_kuliah", menu="biaya_kuliah")
