from pathlib import Path
from ollama import chat

from langchain_community.document_loaders import PyMuPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings

from pdf2image import convert_from_path
import pytesseract

from langchain_classic.schema import Document

# =====================================================
# CONFIG
# =====================================================

PDF_PATH = "IEE Report Al Mir Qasim.pdf"

POPPLER_PATH = r"C:\Users\Dell\Downloads\Release-26.02.0-0\poppler-26.02.0\Library\bin"

IMAGE_DIR = "AL_MIR_QASIM_images"

VECTOR_DB = "AL_MIR_QASIM_vectorstore"

# only run Qwen on these pages
CHART_PAGES = {
   115
}
Path(IMAGE_DIR).mkdir(exist_ok=True)

pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)


# =====================================================
# PDF LOADER
# =====================================================

def load_pdf_hybrid(path):

    # docs = []

    # loader = PyMuPDFLoader(path)
    # pages = loader.load()

    # total_pages = len(pages)

    # print(f"\nTotal pages found: {total_pages}")

    # for i, page in enumerate(pages):

    #     page_num = i + 1

    #     print(f"\n====================")
    #     print(f"Processing page {page_num}")
    #     print(f"====================")

    #     text = page.page_content.strip()

        # -------------------------------------------------
        # PAGE IMAGE
        # -------------------------------------------------
        page_num = 115
        image_path = f"{IMAGE_DIR}/page_{page_num}.png"

        if page_num in CHART_PAGES:


            images = convert_from_path(
                path,
                dpi=150,
                first_page=page_num,
                last_page=page_num,
                poppler_path=POPPLER_PATH
            )

            images[0].save(image_path, "PNG")

        

# =====================================================
# LOAD DOCUMENTS
# =====================================================

print("Loading PDF...")

load_pdf_hybrid(PDF_PATH)


# =====================================================
# CHUNKING
# =====================================================

