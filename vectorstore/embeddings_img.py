from sentence_transformers import SentenceTransformer
from PIL import Image
import os

model = SentenceTransformer('clip-ViT-B-32')

def get_image_embedding(image_path):
    # Buka gambar dan konversi ke format yang sesuai
    image = Image.open(image_path).convert('RGB')
    
    # # Resize gambar jika diperlukan (misalnya, 224x224 untuk model tertentu)
    # image = image.resize((224, 224))
    
    # # Konversi gambar ke array numpy
    # image_array = np.array(image)
    
    # Dapatkan embedding menggunakan model
    embedding = model.encode(image).tolist()
    
    return embedding