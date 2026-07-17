from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

loader = PyPDFLoader("IEE Report Azam LPG.pdf")
pages = loader.load()

# Add explicit page_label to each page
for p in pages:
    p.metadata["page"] = p.metadata.get("page_label", str(p.metadata.get("page", 0) + 1))

splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
chunks = splitter.split_documents(pages)

embeddings = HuggingFaceEmbeddings(model_name="BAAI/bge-large-en-v1.5")
print("Creating vector store... Please wait.")
vectorstore = FAISS.from_documents(chunks, embeddings)

vectorstore.save_local("AzamLPG_vectorstore")
print("Vector store saved locally as 'AzamLPG_vectorstore'.")

results = vectorstore.similarity_search("What is the document about?", k=3)
for i, doc in enumerate(results):
    print(f"\n--- Result {i+1} (Page {doc.metadata.get('page', '?')}) ---")
    print(doc.page_content[:200])
