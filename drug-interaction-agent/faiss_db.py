# create_faiss_db.py

from embedding_utils import build_faiss_from_pdfs

pdf_folder_path = "./data"  # Make sure your PDFs are here
db_path = "./faiss_drug_db"

build_faiss_from_pdfs(pdf_folder_path, db_path)
print("✅ FAISS database created successfully!")


