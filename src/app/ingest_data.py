from langchain_community.document_loaders import CSVLoader
from langchain_chroma import Chroma
from langchain_community.embeddings import SentenceTransformerEmbeddings

print("Starting data ingestion...")

# 1. Load the documents from the CSV file
loader = CSVLoader(file_path="src/app/data/faq.csv", source_column="question")
documents = loader.load()
print(f"Loaded {len(documents)} documents.")

# 2. Initialize the embedding model (runs locally)
embeddings = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")
print("Embedding model loaded.")

# 3. Create and persist the vector store
# This will create a 'db' folder in your project root
vector_store = Chroma.from_documents(
    documents=documents, 
    embedding=embeddings,
    persist_directory="./db"
)

print("Data ingestion complete. Vector store created in './db' directory.")