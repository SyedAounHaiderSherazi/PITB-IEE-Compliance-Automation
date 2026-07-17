"""
Debug script to check LLM output for one section.
"""
import os, sys, docx
from dotenv import load_dotenv
load_dotenv()

from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate

embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
llm = ChatGroq(model="llama-3.1-8b-instant")

report_name = sys.argv[1]
vs_path = {
    "Sialkot": "Sialkot_vectorstore",
    "Skyline": "Skyline_vectorstore",
    "Turbo Fill": "TurboFill_vectorstore",
}[report_name]

vs = FAISS.load_local(vs_path, embeddings, allow_dangerous_deserialization=True)

guidelines_doc = docx.Document("final Revised Punjab Oil & Gas Guidelines.docx")
guidelines_full_text = "\n".join(p.text for p in guidelines_doc.paragraphs)

# Search
vs_results = vs.similarity_search_with_score(guidelines_full_text[:1500], k=8)
iee_excerpts = "\n\n".join(
    f"[IEE Page {d.metadata.get('page', '?')} | Score: {score:.4f}]\n{d.page_content[:400]}"
    for d, score in vs_results
)
print("=== IEE EXCERPTS ===")
print(iee_excerpts[:2000])
print()

# Try LLM
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are comparing an IEE Report against the Punjab EPA Oil & Gas Sectoral Guidelines. The IEE is for a Oil & Gas Facility. Judge it fairly for its project type.\n\nRating definitions:\n- FULLY COMPLIANT: Core intent addressed.\n- PARTIALLY COMPLIANT: Touches topic but misses elements.\n- NOT COMPLIANT: Topic relevant but absent.\n- NOT APPLICABLE: Section not part of this project.\n\nOutput exactly:\nGuideline Requirement: <restate>\nIEE Coverage: <what IEE says, with page numbers>\nCompliance Rating: <FULLY COMPLIANT | PARTIALLY COMPLIANT | NOT COMPLIANT | NOT APPLICABLE>\nDetailed Analysis:\n<explain rating>\nRecommendations:\n<suggestions if needed>"),
    ("human", "Guidelines Section (1.1 Scope of Guidelines):\n{guideline_text}\n\nRelevant IEE Excerpts (with page numbers):\n{iee_excerpts}")
])
chain = prompt | llm
resp = chain.invoke({"section_id": "1.1 Scope of Guidelines", "guideline_text": guidelines_full_text[:2000], "iee_excerpts": iee_excerpts[:5000]})
output = resp.content if hasattr(resp, "content") else str(resp)
print("=== LLM OUTPUT ===")
print(output)
