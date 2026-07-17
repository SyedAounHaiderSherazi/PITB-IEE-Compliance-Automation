"""Debug vectorstore content."""
import os
os.environ["HF_HOME"] = ".hf_cache"
from dotenv import load_dotenv
load_dotenv()
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings

embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
vs = FAISS.load_local("Sialkot_vectorstore", embeddings, allow_dangerous_deserialization=True)
print("Total vectors:", vs.index.ntotal)
results = vs.similarity_search("overview introduction project description", k=3)
for i, d in enumerate(results):
    print(f"--- Result {i+1} (page {d.metadata.get('page','?')}) ---")
    print(d.page_content[:500])
    print()
