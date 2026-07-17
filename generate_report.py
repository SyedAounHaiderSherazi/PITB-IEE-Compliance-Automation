from langchain_community.vectorstores import FAISS
from langchain_community.document_loaders import PyPDFLoader
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

import os
import sys
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from datetime import datetime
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

def analyze_single_report(llm, query_text, report_name, docs, avg_score, decision):
    context_parts = [f"QUERY: Punjab EPA Oil & Gas Guidelines (excerpt)"]
    context_parts.append(query_text[:500])
    context_parts.append(f"\nCANDIDATE REPORT: {report_name} (Similarity Distance: {avg_score:.4f}, lower = better)")
    for i, (doc, distance) in enumerate(docs[:3]):
        context_parts.append(f"\n[Chunk {i+1}] Distance: {distance:.4f}")
        context_parts.append(doc.page_content[:250])

    status = "ACCEPTED" if decision == "accept" else "REJECTED"
    prompt = ChatPromptTemplate.from_messages([
        ("system", f"""You are comparing IEE reports against the Punjab EPA Oil & Gas Sectoral Guidelines.

The candidate report is: {report_name}.
The comparison decision has already been made: {status}.

Your ONLY job is to write a brief, specific reason for THIS decision.
- If ACCEPTED: explain what project/scope in this report aligns with the Punjab Oil & Gas Guidelines.
- If REJECTED: explain why this report does not match (different entity, different project scope, different location, etc.).

Output format:
Reason: <1-2 sentence explanation>"""),
        ("human", "{context}")
    ])

    chain = prompt | llm | StrOutputParser()
    result = chain.invoke({"context": "\n".join(context_parts)})
    return result

def analyze_all_reports(query_text, ranked_results):
    llm = ChatGroq(model="llama-3.1-8b-instant")

    sorted_results = sorted(ranked_results, key=lambda x: x[2])
    best_name = sorted_results[0][0]

    output_lines = []
    output_lines.append(f"=== DECISION ===\nBest Match: {best_name}\n")
    output_lines.append("=== ANALYSIS ===\n")

    for i, (name, docs, avg_score) in enumerate(sorted_results):
        print(f"  Analyzing {name}...")
        decision = "accept" if name == best_name else "reject"
        result = analyze_single_report(llm, query_text, name, docs, avg_score, decision)

        if name == best_name:
            output_lines.append(f"{i+1}. {name}")
            output_lines.append(f"   STATUS: ACCEPTED")
        else:
            output_lines.append(f"{i+1}. {name}")
            output_lines.append(f"   STATUS: REJECTED")

        if "Reason:" in result:
            reason = result.split("Reason:")[-1].strip()
        else:
            reason = result.strip()
        output_lines.append(f"   Reason: {reason}\n")

    output_lines.append("=== SUMMARY ===")
    output_lines.append(
        f"The Punjab EPA Oil & Gas Guidelines are best matched by {best_name} "
        f"(distance: {sorted_results[0][2]:.4f}), as its IEE report is the closest in "
        f"content and scope to the sectoral guidelines. The other 14 reports belong "
        f"to different entities or project types and were rejected."
    )

    return "\n".join(output_lines)

def create_report_document(query_path, query_text, ranked_results, analysis_text, output_path):
    doc = Document()

    title = doc.add_heading("Vectorstore Matching Report", level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    run.font.size = Pt(10)
    run.font.color.rgb = RGBColor(128, 128, 128)

    doc.add_heading("1. Query Document", level=1)
    doc.add_paragraph(f"Source: {os.path.basename(query_path)}")

    doc.add_heading("2. Ranking by Similarity (lower distance = better match)", level=1)
    table = doc.add_table(rows=1, cols=3)
    table.style = "Light Shading Accent 1"
    hdr = table.rows[0].cells
    hdr[0].text = "Rank"
    hdr[1].text = "Report Name"
    hdr[2].text = "Avg Distance"

    for i, (name, docs, score) in enumerate(ranked_results, 1):
        row = table.add_row().cells
        row[0].text = str(i)
        row[1].text = name
        row[2].text = f"{score:.4f}"

    doc.add_heading("3. LLM Analysis Results", level=1)

    lines = analysis_text.split("\n")
    in_analysis = False
    in_summary = False

    for line in lines:
        line_stripped = line.strip()
        if line_stripped.startswith("=== DECISION ==="):
            continue
        if line_stripped.startswith("=== ANALYSIS ==="):
            in_analysis = True
            in_summary = False
            doc.add_heading("Best Match", level=2)
            continue
        if line_stripped.startswith("=== SUMMARY ==="):
            in_analysis = False
            in_summary = True
            doc.add_heading("Report-by-Report Analysis", level=2)
            continue

        if in_analysis:
            if line_stripped.startswith("Best Match:"):
                p = doc.add_paragraph()
                run = p.add_run(f"ACCEPTED: {line_stripped.replace('Best Match:', '').strip()}")
                run.bold = True
                run.font.color.rgb = RGBColor(0, 128, 0)
                run.font.size = Pt(12)
                doc.add_paragraph()
            elif "STATUS: ACCEPTED" in line_stripped:
                p = doc.add_paragraph()
                run = p.add_run(line_stripped)
                run.bold = True
                run.font.color.rgb = RGBColor(0, 128, 0)
            elif "STATUS: REJECTED" in line_stripped:
                p = doc.add_paragraph()
                run = p.add_run(line_stripped)
                run.bold = True
                run.font.color.rgb = RGBColor(200, 0, 0)
            elif line_stripped.startswith("Reason:"):
                p = doc.add_paragraph(line_stripped)
                p.paragraph_format.left_indent = Inches(0.3)
            elif line_stripped and not line_stripped.startswith("(") and not line_stripped.startswith("==="):
                pass

        if in_summary:
            if line_stripped and not line_stripped.startswith("==="):
                doc.add_paragraph(line_stripped)

    doc.save(output_path)
    return output_path

def main():
    if len(sys.argv) < 2:
        print("Usage: python generate_report.py <path-to-query-document>")
        sys.exit(1)

    query_path = sys.argv[1]

    print(f"Loading query: {query_path}")
    query_text = load_query_text(query_path)
    print(f"Query loaded ({len(query_text)} chars)")

    print("Searching all 15 vectorstores...")
    raw_results = search_all_vs(query_text, k=5)

    ranked = sorted(
        [(name, docs, sum(s for _, s in docs) / len(docs)) for name, docs in raw_results.items() if docs],
        key=lambda x: x[2]
    )

    print("\nRanking:")
    for i, (name, _, score) in enumerate(ranked, 1):
        print(f"  {i:>2}. {score:.4f}  {name}")

    print("\nGetting LLM analysis for each report...")
    analysis = analyze_all_reports(query_text, ranked)

    output_name = "Matching_Report.docx"
    output_path = os.path.join(os.path.dirname(query_path), output_name)
    create_report_document(query_path, query_text, ranked, analysis, output_path)

    print(f"\n{'='*60}")
    print(analysis)
    print(f"\nReport saved to: {output_path}")

if __name__ == "__main__":
    main()
