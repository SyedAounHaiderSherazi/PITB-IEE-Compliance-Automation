from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings


loader = PyPDFLoader("IEE Report Diamond LPG.pdf")
pages = loader.load()

splitter = RecursiveCharacterTextSplitter(
    chunk_size=500, chunk_overlap=50)

chunks = splitter.split_documents(pages)

embeddings = HuggingFaceEmbeddings(
    model_name="BAAI/bge-large-en-v1.5"
)
print("Creating vector store... Please wait.")
vectorstore = FAISS.from_documents(chunks, embeddings)

vectorstore.save_local("LPG_vectorstore")
print("Vector store saved locally as 'LPG_vectorstore'.")

results = vectorstore.similarity_search("What is the document about?", k=3)
for i,doc in enumerate(results):
    print(f"\n--- Result {i+1} ---")
    print(doc.page_content)























# from pathlib import Path
# from ollama import chat

# from langchain_community.document_loaders import PyMuPDFLoader
# from langchain_text_splitters import RecursiveCharacterTextSplitter
# from langchain_community.vectorstores import FAISS
# from langchain_huggingface import HuggingFaceEmbeddings

# from pdf2image import convert_from_path
# import pytesseract

# from langchain_classic.schema import Document

# # =====================================================
# # CONFIG
# # =====================================================

# PDF_PATH = "CAbook60pgs.pdf"

# POPPLER_PATH = r"C:\Users\Dell\Downloads\Release-26.02.0-0\poppler-26.02.0\Library\bin"

# IMAGE_DIR = "ca_images"

# VECTOR_DB = "ca_60pgs_db"

# # only run Qwen on these pages
# CHART_PAGES = {
#      28 ,29, 31, 47, 48, 51, 60
# }
# Path(IMAGE_DIR).mkdir(exist_ok=True)

# pytesseract.pytesseract.tesseract_cmd = (
#     r"C:\Program Files\Tesseract-OCR\tesseract.exe"
# )

# # =====================================================
# # CHART EXTRACTION
# # =====================================================

# def extract_chart_data(image_path):

#     print(f"\nRunning Qwen on: {image_path}")

#     try:

#         response = chat(
#             model="qwen2.5vl:7b",
#             messages=[
#                 {
#                     "role": "user",
#                     "content": """
# You are an expert chart and table extraction system.

# Analyze the page.

# If charts exist:
# - Extract chart title
# - Extract x-axis label
# - Extract y-axis label
# - Extract all visible values

# If tables exist:
# - Extract rows and columns

# Return structured text.

# Do NOT summarize.
# Do NOT explain trends.
# Only return extracted data.
# """,
#                     "images": [image_path]
#                 }
#             ],
#             options={
#                 "num_ctx": 8192
#             }
#         )

#         result = response["message"]["content"]

#         print("Chart extraction complete.")

#         return result

#     except Exception as e:

#         print("Chart extraction error:", e)

#         return ""

# # =====================================================
# # PDF LOADER
# # =====================================================

# def load_pdf_hybrid(path):

#     docs = []

#     loader = PyMuPDFLoader(path)
#     pages = loader.load()

#     total_pages = len(pages)

#     print(f"\nTotal pages found: {total_pages}")

#     for i, page in enumerate(pages):

#         page_num = i + 1

#         print(f"\n====================")
#         print(f"Processing page {page_num}")
#         print(f"====================")

#         text = page.page_content.strip()

#         # -------------------------------------------------
#         # PAGE IMAGE
#         # -------------------------------------------------

#         image_path = f"{IMAGE_DIR}/page_{page_num}.png"

#         if not Path(image_path).exists():

#             images = convert_from_path(
#                 path,
#                 dpi=150,
#                 first_page=page_num,
#                 last_page=page_num,
#                 poppler_path=POPPLER_PATH
#             )

#             images[0].save(image_path, "PNG")

#         # -------------------------------------------------
#         # TEXT
#         # -------------------------------------------------

#         if text:

#             docs.append(
#                 Document(
#                     page_content=text,
#                     metadata={
#                         "page": page_num,
#                         "source": "text",
#                         "image_path": image_path
#                     }
#                 )
#             )

#         # -------------------------------------------------
#         # OCR
#         # -------------------------------------------------

#         if (
#             len(text) < 100
#             or "Figure" in text
#             or "Table" in text
#         ):

#             print("Running OCR...")

#             image = convert_from_path(
#                 path,
#                 dpi=150,
#                 first_page=page_num,
#                 last_page=page_num,
#                 poppler_path=POPPLER_PATH
#             )[0]

#             ocr_text = pytesseract.image_to_string(image)

#             if len(ocr_text.strip()) > 30:

#                 docs.append(
#                     Document(
#                         page_content="OCR_DATA\n\n" + ocr_text,
#                         metadata={
#                             "page": page_num,
#                             "source": "ocr",
#                             "image_path": image_path
#                         }
#                     )
#                 )

#         # -------------------------------------------------
#         # CHART EXTRACTION
#         # -------------------------------------------------

#         if page_num in CHART_PAGES:

#             chart_text = extract_chart_data(image_path)

#             if len(chart_text.strip()) > 50:

#                 docs.append(
#                     Document(
#                         page_content="CHART_DATA\n\n" + chart_text,
#                         metadata={
#                             "page": page_num,
#                             "source": "chart_extraction",
#                             "image_path": image_path
#                         }
#                     )
#                 )

#                 print(
#                     f"Added chart extraction for page {page_num}"
#                 )

#     return docs

# # =====================================================
# # LOAD DOCUMENTS
# # =====================================================

# print("Loading PDF...")

# docs = load_pdf_hybrid(PDF_PATH)

# print(f"\nDocuments created: {len(docs)}")

# # =====================================================
# # CHUNKING
# # =====================================================

# splitter = RecursiveCharacterTextSplitter(
#     chunk_size=1000,
#     chunk_overlap=200
# )

# chunks = splitter.split_documents(docs)

# print(f"Chunks created: {len(chunks)}")

# # =====================================================
# # EMBEDDINGS
# # =====================================================

# embeddings = HuggingFaceEmbeddings(
#     model_name="BAAI/bge-large-en-v1.5"
# )

# # =====================================================
# # VECTOR STORE
# # =====================================================

# print("\nCreating FAISS vector store...")

# vectorstore = FAISS.from_documents(
#     chunks,
#     embeddings
# )

# vectorstore.save_local(VECTOR_DB)

# print("\nDone.")
# print(f"Saved to: {VECTOR_DB}")