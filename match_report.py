from langchain_community.vectorstores import FAISS
from langchain_community.document_loaders import PyPDFLoader
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

import os
import docx
from dotenv import load_dotenv
load_dotenv()

VECTORSTORES = {
    "Al Mir Qasim": "AlMirQasim_vectorstore",
    "Diamond LPG": "DiamondLPG_vectorstore",
    "Energix": "Energix_vectorstore",
    "GASCO": "GASCO_vectorstore",
    "Haji Shabbir": "Haji_vectorstore",
    "Hunjra": "Hunjra_vectorstore",
    "Johar Petrol": "Johar_vectorstore",
    "KSM LPG": "KSMLPG_vectorstore",
    "KTH": "KTH_vectorstore",
    "LPG": "LPG_vectorstore",
    "Pasrur": "Pasroor_vectorstore",
    "Pure Gas": "PUREGAS_vectorstore",
    "Sialkot": "Sialkot_vectorstore",
    "Skyline": "Skyline_vectorstore",
    "Turbo Fill": "TurboFill_vectorstore",
}

embeddings = HuggingFaceEmbeddings(model_name="BAAI/bge-large-en-v1.5")

def load_query_text(path):
    ext = os.path.splitext(path)[1].lower()
    if ext == ".pdf":
        loader = PyPDFLoader(path)
        pages = loader.load()
        return "\n".join(p.page_content for p in pages[:10])
    elif ext == ".docx":
        doc = docx.Document(path)
        text = "\n".join(p.text for p in doc.paragraphs)
        return text[:15000]
    else:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()

def search_all_vs(query_text, k=5):
    results = {}
    for name, path in VECTORSTORES.items():
        vs = FAISS.load_local(path, embeddings, allow_dangerous_deserialization=True)
        docs = vs.similarity_search_with_score(query_text, k=k)
        results[name] = docs
    return results

def format_results(results):
    lines = []
    for name, docs in sorted(results.items(), key=lambda x: sum(s for _, s in x[1]) / len(x[1]) if x[1] else 999):
        if not docs:
            continue
        avg_score = sum(s for _, s in docs) / len(docs)
        lines.append(f"\n{'='*40}")
        lines.append(f"REPORT: {name}  |  Avg Distance: {avg_score:.4f}")
        lines.append(f"{'='*40}")
        for i, (doc, distance) in enumerate(docs[:2]):
            lines.append(f"[Chunk {i+1}] Dist: {distance:.4f}")
            lines.append(doc.page_content[:200])
    return "\n".join(lines)

def main():
    import sys
    if len(sys.argv) > 1:
        query_source = sys.argv[1]
    else:
        query_source = input("Enter report path (PDF) or paste query text: ").strip()

    if os.path.isfile(query_source):
        print(f"\nLoading query from: {query_source}")
        query_text = load_query_text(query_source)
    else:
        query_text = query_source

    print(f"\nQuery ({len(query_text)} chars): {query_text[:300]}...\n")

    print("Searching all 15 vectorstores...")
    results = search_all_vs(query_text, k=5)

    ranked = sorted(
        [(name, sum(s for _, s in docs) / len(docs)) for name, docs in results.items() if docs],
        key=lambda x: x[1]
    )

    print("\n" + "="*60)
    print("RANKING BY SIMILARITY DISTANCE (lower = better match)")
    print("="*60)
    for i, (name, score) in enumerate(ranked, 1):
        print(f"  {i:>2}. {score:.4f}  {name}")

    llm = ChatGroq(model="llama-3.1-8b-instant")
    summary = format_results(results)

    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are a report matching expert. Your job is to compare a query report against 15 candidate reports and determine which one is the best match.

For each candidate, decide:
- ACCEPTED: it is clearly the best match for the query
- REJECTED: it does not match

Output your analysis in this format:

=== DECISION ===
Best Match: [report name]

=== ANALYSIS ===
1. [Report Name] - ACCEPTED
   Reason: [specific justification based on content overlap]

2. [Report Name] - REJECTED
   Reason: [why it doesn't match]

... (all 15 reports)

=== SUMMARY ===
[1-2 sentence conclusion]"""),
        ("human", """QUERY REPORT (first 300 chars):
{query}

SIMILARITY SEARCH RESULTS FROM ALL 15 VECTORSTORES:
{results}

Analyze these results carefully. Look at the content chunks retrieved from each report to determine which one is the true match for the query.""")
    ])

    chain = prompt | llm | StrOutputParser()
    print("\n--- LLM Analysis ---\n")
    response = chain.invoke({"query": query_text[:600], "results": summary[:6000]})
    print(response)

if __name__ == "__main__":
    main()
