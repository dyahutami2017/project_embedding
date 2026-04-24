import PyPDF2
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from vectorstore.embeddings_img import get_image_embedding
import os
import uuid

# Gunakan ":memory:" untuk pengujian cepat
client = QdrantClient("http://diai.dinamika.ac.id:14533")
collection_name = "img_collection_dinamika"
# Membuat Collection (seperti tabel di SQL)
# Pastikan 'size' sesuai dengan dimensi model embedding Anda (384 untuk MiniLM)

if not client.collection_exists(collection_name):
    client.create_collection(
        collection_name=collection_name,
        vectors_config=VectorParams(size=512, distance=Distance.COSINE),
    )

def ingest_images(image_folder):
    points = []
    for i, filename in enumerate(os.listdir(image_folder)):
        if filename.endswith(('.png', '.jpg', '.jpeg')):
            img_path = os.path.join(image_folder, filename)
            print(f"Memproses: {filename}...")
            
            try:
                # 2. Ubah Gambar menjadi Vektor (Embedding)
                img_vector = get_image_embedding(img_path)
                
                # 3. Simpan ke Qdrant
                points.append(
                    PointStruct(
                        id=str(uuid.uuid4()),
                        vector=img_vector,
                        payload={"filename": filename, "path": img_path}
                    )
                )
            except Exception as e:
                print(f"Gagal memproses {filename}: {e}")

    client.upsert(collection_name=collection_name, points=points)
    print(f"Berhasil memasukkan {len(points)} gambar.")

def ingest_single_image(img_path):
    # 1. Pastikan file ada
    if not os.path.isfile(img_path):
        print(f"File {img_path} tidak ditemukan.")
        return

    # 2. Ubah Gambar menjadi Vektor
    # img = Image.open(img_path)
    img_vector = get_image_embedding(img_path)
    
    # 3. Simpan ke Qdrant
    point = PointStruct(
        id=1, # Gunakan ID unik atau UUID
        vector=img_vector,
        payload={"filename": os.path.basename(img_path), "path": img_path}
    )
    
    client.upsert(collection_name=collection_name, points=[point])
    print(f"Berhasil memasukkan {img_path}")

# Panggil fungsinya langsung ke file
# ingest_single_image("S2_Bisnis_Digital.jpg")

# Atau untuk folder
ingest_images("images")