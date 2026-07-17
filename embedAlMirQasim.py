from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings


loader = PyPDFLoader("IEE Report Al Mir Qasim.pdf")
pages = loader.load()

splitter = RecursiveCharacterTextSplitter(
    chunk_size=500, chunk_overlap=50)

chunks = splitter.split_documents(pages)

embeddings = HuggingFaceEmbeddings(
    model_name="BAAI/bge-large-en-v1.5"
)
print("Creating vector store... Please wait.")
vectorstore = FAISS.from_documents(chunks, embeddings)

vectorstore.save_local("AlMirQasim_vectorstore")
print("Vector store saved locally as 'AlMirQasim_vectorstore'.")

results = vectorstore.similarity_search("What is the document about?", k=3)
for i,doc in enumerate(results):
    print(f"\n--- Result {i+1} ---")
    print(doc.page_content)