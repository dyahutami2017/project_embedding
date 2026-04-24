import PyPDF2
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams
from vectorstore.embeddings import get_embedding

# Gunakan ":memory:" untuk pengujian cepat
client = QdrantClient("http://diai.dinamika.ac.id:14533")
collection_name = "text_collection_dinamika"
# Membuat Collection (seperti tabel di SQL)
# Pastikan 'size' sesuai dengan dimensi model embedding Anda (384 untuk MiniLM)
if client.collection_exists(collection_name):
    # 2. Jika ada, hapus (opsional, jika Anda ingin mulai dari nol)
    client.delete_collection(collection_name)

# 3. Buat koleksi baru
client.create_collection(
    collection_name=collection_name,
    vectors_config=VectorParams(size=384, distance=Distance.COSINE),
)

# Contoh dokumen
documents = [
    "Fasilitas Universitas Dinamika",
    "Fasiltas Umum",
    "Fasilitas Perpustakaan",
]

# Menambahkan dokumen ke Collection
for idx, doc in enumerate(documents):
    embedding = get_embedding(doc)
    print(f"Dokumen: {doc}")
    print(f"Embedding: {embedding}")
    client.upsert(
        collection_name="my_documents",
        points=[
            {
                "id": idx,
                "vector": embedding,
                "payload": {"text": doc},
            }
        ],
    )