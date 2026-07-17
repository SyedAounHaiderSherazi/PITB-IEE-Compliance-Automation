"""
Comprehensive IEE vs Guidelines Comparison Report Generator
Compares a single IEE report (via its FAISS vectorstore) against the
Punjab Oil & Gas Sectoral Guidelines section-by-section, producing
a detailed Word document with compliance ratings and explanations.
"""

import os
import sys
import time
import re
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from datetime import datetime
from dotenv import load_dotenv

from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.prompts import ChatPromptTemplate

load_dotenv()

from groq import Groq
_groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))
_GROQ_MODEL = "llama-3.1-8b-instant"

class _SimpleLLM:
    def __init__(self, prompt_template):
        self.prompt = prompt_template
    def invoke(self, variables):
        msgs = self.prompt.format_messages(**variables)
        groq_msgs = []
        for m in msgs:
            role = "system" if m.type == "system" else "user" if m.type == "human" else "assistant"
            groq_msgs.append({"role": role, "content": m.content})
        for attempt in range(5):
            try:
                resp = _groq_client.chat.completions.create(
                    model=_GROQ_MODEL,
                    messages=groq_msgs,
                    max_tokens=2000,
                    temperature=0.1
                )
                text = resp.choices[0].message.content or ""
                return type("AIMessage", (), {"content": text})()
            except Exception as e:
                msg = str(e)
                retry_seconds = 0
                m = re.search(r"try again in (\d+)m(\d+(?:\.\d+)?)s", msg)
                if m:
                    retry_seconds = int(m.group(1)) * 60 + float(m.group(2))
                elif "429" in msg or "Rate limit" in msg:
                    retry_seconds = 60
                if retry_seconds > 0 and attempt < 4:
                    wait = min(retry_seconds + 5, 300)
                    print(f"\n  [Rate limited, waiting {wait:.0f}s...]", flush=True)
                    time.sleep(wait)
                    continue
                return type("AIMessage", (), {"content": f"Error: {type(e).__name__}: {e}"})()

def _make_chain(prompt_template):
    return _SimpleLLM(prompt_template)

# =====================================================
# CONFIG
# =====================================================

GUIDELINES_PATH = "final Revised Punjab Oil & Gas Guidelines.docx"

OIL_GAS_STORES = {
    "Al Mir Qasim": "AlMirQasim_vectorstore",
    "Azam LPG": "AzamLPG_vectorstore",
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

ALL_GUIDELINE_SECTIONS = [
    ("1.1 Scope of Guidelines", "1. INTRODUCTION"),
    ("1.2 Context", "1. INTRODUCTION"),
    ("1.3 Environmental Approval", "1. INTRODUCTION"),
    ("2.1 Oil and Gas Exploration/Production", "2. PROJECT PROFILE"),
    ("2.2 Drilling Projects", "2. PROJECT PROFILE"),
    ("2.3 Bulk Oil Storage Depots", "2. PROJECT PROFILE"),
    ("2.4 Fuel/Oil Storage Facilities", "2. PROJECT PROFILE"),
    ("4.1 Surveying", "4. IMPACTS AND MITIGATION MEASURES"),
    ("4.2 Land Use", "4. IMPACTS AND MITIGATION MEASURES"),
    ("4.3 Seismic Operations", "4. IMPACTS AND MITIGATION MEASURES"),
    ("4.4 Well Site Location and Preparation", "4. IMPACTS AND MITIGATION MEASURES"),
    ("4.5 Camp for Exploration Operations", "4. IMPACTS AND MITIGATION MEASURES"),
    ("4.6 Road Location, Construction and Maintenance", "4. IMPACTS AND MITIGATION MEASURES"),
    ("4.7 Drilling Activities", "4. IMPACTS AND MITIGATION MEASURES"),
    ("4.8 Groundwater and Water Supply", "4. IMPACTS AND MITIGATION MEASURES"),
    ("4.9 Drilling Fluid and Drilling Wastes", "4. IMPACTS AND MITIGATION MEASURES"),
    ("4.10 Power Supply", "4. IMPACTS AND MITIGATION MEASURES"),
    ("4.12 Wastewater Discharge", "4. IMPACTS AND MITIGATION MEASURES"),
    ("4.13 Flora and Fauna", "4. IMPACTS AND MITIGATION MEASURES"),
    ("4.14 Socio-Economic Impacts", "4. IMPACTS AND MITIGATION MEASURES"),
    ("4.15 LPG Storage and Handling", "4. IMPACTS AND MITIGATION MEASURES"),
    ("4.16 Well Testing", "4. IMPACTS AND MITIGATION MEASURES"),
    ("4.17 Control of Sub-Contractors", "4. IMPACTS AND MITIGATION MEASURES"),
    ("4.18 Pipeline Management", "4. IMPACTS AND MITIGATION MEASURES"),
    ("4.19 Oil Refinery Operations", "4. IMPACTS AND MITIGATION MEASURES"),
    ("4.20 Operational Health and Safety", "4. IMPACTS AND MITIGATION MEASURES"),
    ("4.21 Traffic and Transport Management", "4. IMPACTS AND MITIGATION MEASURES"),
    ("4.22 Well Abandonment and Site Restoration", "4. IMPACTS AND MITIGATION MEASURES"),
    ("4.23 Decommissioning & Closure Plan", "4. IMPACTS AND MITIGATION MEASURES"),
    ("Emergency Response Plan", "4. EMERGENCY RESPONSE AND SPILL CONTROL"),
    ("Spill Prevention, Containment and Clean-up", "4. EMERGENCY RESPONSE AND SPILL CONTROL"),
    ("5. MONITORING AND REPORTING", None),
]

# Core sections always analyzed for any facility type
CORE_SECTIONS = {
    "1.1 Scope of Guidelines", "1.2 Context", "1.3 Environmental Approval",
    "4.2 Land Use", "4.10 Power Supply", "4.12 Wastewater Discharge",
    "4.13 Flora and Fauna", "4.14 Socio-Economic Impacts",
    "4.17 Control of Sub-Contractors", "4.20 Operational Health and Safety",
    "4.21 Traffic and Transport Management", "4.23 Decommissioning & Closure Plan",
    "Emergency Response Plan", "Spill Prevention, Containment and Clean-up",
    "5. MONITORING AND REPORTING",
}

# Facility type keywords -> (additional applicable sections, excluded sections with reasons)
FACILITY_TYPE_RULES = [
    {
        "keywords": ["lpg", "gas filling", "pure gas", "azam", "diamond", "energix", "haji", "hunjra", "ksm", "turbo", "pasrur", "kth", "al mir"],
        "label": "LPG Storage & Filling Plant",
        "extra_applicable": {
            "2.3 Bulk Oil Storage Depots", "2.4 Fuel/Oil Storage Facilities",
            "4.15 LPG Storage and Handling",
        },
        "excluded": [
            ("2.1 Oil and Gas Exploration/Production", "Project is an LPG storage/filling facility, not exploration/production"),
            ("2.2 Drilling Projects", "Project is an LPG facility, not a drilling project"),
            ("4.1 Surveying", "Geological/seismic surveying not relevant to LPG storage facility"),
            ("4.3 Seismic Operations", "No seismic operations in LPG storage project"),
            ("4.4 Well Site Location and Preparation", "No well drilling in LPG storage project"),
            ("4.5 Camp for Exploration Operations", "No exploration camp needed for LPG facility"),
            ("4.6 Road Location, Construction and Maintenance", "Not a primary concern for this project type"),
            ("4.7 Drilling Activities", "No drilling in LPG storage project"),
            ("4.8 Groundwater and Water Supply", "No drilling/groundwater impact from drilling activities"),
            ("4.9 Drilling Fluid and Drilling Wastes", "No drilling fluids generated at LPG facility"),
            ("4.16 Well Testing", "No well testing in LPG storage project"),
            ("4.18 Pipeline Management", "No transmission pipelines in this project scope"),
            ("4.19 Oil Refinery Operations", "Not a refinery project"),
            ("4.22 Well Abandonment and Site Restoration", "No wells to abandon"),
        ],
    },
    {
        "keywords": ["petrol", "gas station", "fuel retail", "johar"],
        "label": "Petrol Station / Fuel Retail Outlet",
        "extra_applicable": {
            "2.3 Bulk Oil Storage Depots", "2.4 Fuel/Oil Storage Facilities",
        },
        "excluded": [
            ("2.1 Oil and Gas Exploration/Production", "Project is a fuel retail outlet, not exploration/production"),
            ("2.2 Drilling Projects", "Not a drilling project"),
            ("4.1 Surveying", "Not relevant to a fuel retail outlet"),
            ("4.3 Seismic Operations", "No seismic operations in this project"),
            ("4.4 Well Site Location and Preparation", "No well drilling in this project"),
            ("4.5 Camp for Exploration Operations", "No exploration camp needed"),
            ("4.6 Road Location, Construction and Maintenance", "Not a primary concern for this project type"),
            ("4.7 Drilling Activities", "No drilling in this project"),
            ("4.8 Groundwater and Water Supply", "No drilling/groundwater impact"),
            ("4.9 Drilling Fluid and Drilling Wastes", "No drilling fluids generated"),
            ("4.15 LPG Storage and Handling", "Not an LPG facility"),
            ("4.16 Well Testing", "No well testing in this project"),
            ("4.18 Pipeline Management", "No transmission pipelines in this project scope"),
            ("4.19 Oil Refinery Operations", "Not a refinery project"),
            ("4.22 Well Abandonment and Site Restoration", "No wells to abandon"),
        ],
    },
    {
        "keywords": ["gasco", "gas company", "pipeline", "transmission"],
        "label": "Oil & Gas Transmission / Pipeline Project",
        "extra_applicable": {
            "4.18 Pipeline Management",
        },
        "excluded": [
            ("2.1 Oil and Gas Exploration/Production", "Project is gas transmission, not upstream exploration"),
            ("2.2 Drilling Projects", "Not a drilling project"),
            ("4.3 Seismic Operations", "No seismic operations in this project"),
            ("4.4 Well Site Location and Preparation", "No well drilling in this project"),
            ("4.5 Camp for Exploration Operations", "No exploration camp needed"),
            ("4.7 Drilling Activities", "No drilling in this project"),
            ("4.9 Drilling Fluid and Drilling Wastes", "No drilling fluids generated"),
            ("4.15 LPG Storage and Handling", "Not an LPG facility"),
            ("4.16 Well Testing", "No well testing in this project"),
            ("4.19 Oil Refinery Operations", "Not a refinery project"),
            ("4.22 Well Abandonment and Site Restoration", "No wells to abandon"),
        ],
    },
]

# Fallback for unrecognized facility types
FALLBACK_LABEL = "Oil & Gas Facility"
FALLBACK_EXTRA = set()
FALLBACK_EXCLUDED = []

# =====================================================
# HELPERS
# =====================================================

embeddings = HuggingFaceEmbeddings(model_name="BAAI/bge-large-en-v1.5")


def load_guidelines_sections(path):
    doc = docx.Document(path)
    sections = {}
    current_h1 = "HEADER"
    current_h2 = None
    for p in doc.paragraphs:
        text = p.text.strip()
        if not text:
            continue
        if p.style.name.startswith("Heading 1"):
            current_h1 = text
            current_h2 = None
            if current_h1 not in sections:
                sections[current_h1] = {}
        elif p.style.name.startswith("Heading 2"):
            current_h2 = text
            sections.setdefault(current_h1, {})[current_h2] = []
        else:
            if current_h2:
                sections.setdefault(current_h1, {}).setdefault(current_h2, []).append(text)
            else:
                sections.setdefault(current_h1, {}).setdefault("__body__", []).append(text)
    return sections


def get_section_text_v2(sections, search_term):
    parts = []
    for h1, subs in sections.items():
        for h2, content in subs.items():
            if search_term.lower() in h2.lower() or (search_term.lower() in h1.lower() and h2 == "__body__"):
                parts.append(f"=== {h1} / {h2} ===")
                if isinstance(content, list):
                    parts.extend(content)
                else:
                    parts.append(str(content))
    return "\n".join(parts)


CLASSIFY_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are classifying an IEE report for compliance assessment.
Based on the report name and content excerpts, determine the facility/project type.

Output ONLY a single line with the facility type. No explanation, no extra text.

Examples:
LPG Storage & Filling Plant
Petrol Station
Bulk Oil Storage Depot
Oil Refinery
Oil & Gas Exploration Project
Gas Transmission Pipeline Project

Base your answer on the report content, not just the name."""),
    ("human", "Report Name: {report_name}\n\nIEE Excerpts:\n{iee_excerpts}")
])

def classify_report(report_name, iee_excerpts):
    chain = _make_chain(CLASSIFY_PROMPT)
    result = chain.invoke({"report_name": report_name, "iee_excerpts": iee_excerpts[:3000]})
    raw_type = (result.content if hasattr(result, 'content') else str(result)).strip()

    print(f"  Raw classification: {raw_type}")

    # Match against known facility types
    name_lower = (report_name + " " + raw_type).lower()
    for rule in FACILITY_TYPE_RULES:
        if any(kw in name_lower for kw in rule["keywords"]):
            facility_type = rule["label"]
            applicable = CORE_SECTIONS | rule["extra_applicable"]
            excluded = rule["excluded"]
            print(f"  Matched rule: {facility_type}")
            return facility_type, applicable, excluded

    # Fallback
    print(f"  No rule match, using fallback")
    all_names = {s[0] for s in ALL_GUIDELINE_SECTIONS}
    return FALLBACK_LABEL, all_names, []


def make_compliance_prompt(facility_type):
    return ChatPromptTemplate.from_messages([
        ("system", f"""You are comparing an IEE Report against the Punjab EPA Oil & Gas Sectoral Guidelines.
The IEE is for a {facility_type}. Judge it fairly for its project type.

Rating definitions:
- FULLY COMPLIANT: Core intent of this section is addressed for a {facility_type}.
- PARTIALLY COMPLIANT: Touches on the topic but misses significant expected elements.
- NOT COMPLIANT: Topic is relevant and required for this project but absent.
- NOT APPLICABLE: Section relates to activities not part of a {facility_type}.

CRITICAL — Cite IEE page numbers and Guidelines section numbers in your analysis.

Output exactly:
Guideline Requirement: <restate with section number>
IEE Coverage: <what the IEE says, with page numbers>
Compliance Rating: <FULLY COMPLIANT | PARTIALLY COMPLIANT | NOT COMPLIANT | NOT APPLICABLE>
Detailed Analysis:
<explain the rating, note what IS covered before any gaps>
Recommendations:
<suggestions only if NOT or PARTIALLY compliant>
"""),
        ("human", "Guidelines Section ({section_id}):\n{guideline_text}\n\nRelevant IEE Excerpts (with page numbers):\n{iee_excerpts}")
    ])

COMPLIANCE_PROMPT = make_compliance_prompt("LPG Storage & Filling Plant")

def assess_compliance(guideline_text, iee_excerpts, section_id="", max_guideline_chars=3000, max_iee_chars=6000):
    truncated_guideline = guideline_text[:max_guideline_chars]
    truncated_iee = iee_excerpts[:max_iee_chars]
    chain = _make_chain(COMPLIANCE_PROMPT) 
    try:
        result = chain.invoke({"section_id": section_id, "guideline_text": truncated_guideline, "iee_excerpts": truncated_iee})
        return result.content if hasattr(result, 'content') else str(result)
    except Exception as e:
        return f"Error in LLM call: {e}"


# =====================================================
# DOCUMENT GENERATION
# =====================================================

def create_comprehensive_report(report_name, facility_type, excluded_sections, analysis_results, output_path):
    """Generate the comprehensive Word document."""
    doc = Document()

    # --- Title ---
    title = doc.add_heading("Compliance Assessment Report", level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitle.add_run(f"IEE Report: {report_name}")
    run.bold = True
    run.font.size = Pt(14)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(f"Against: Punjab EPA Oil & Gas Sectoral Guidelines (SG-15 Revised, June 2026)")
    run.font.size = Pt(10)
    run.font.color.rgb = RGBColor(100, 100, 100)

    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p2.add_run(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor(128, 128, 128)

    doc.add_paragraph()  # spacer

    # --- 1. Executive Summary ---
    doc.add_heading("1. Executive Summary", level=1)
    doc.add_paragraph(
        f"This report presents a detailed, section-by-section compliance assessment of the "
        f"Initial Environmental Examination (IEE) Report for \"{report_name}\" against the "
        f"Punjab Environmental Protection Agency's Oil & Gas Sectoral Guidelines (SG-15, Revised June 2026)."
    )

    # Count compliance ratings
    ratings = [r.get("rating", "NOT ASSESSED") for r in analysis_results]
    fully = ratings.count("FULLY COMPLIANT")
    partial = ratings.count("PARTIALLY COMPLIANT")
    not_comp = ratings.count("NOT COMPLIANT")
    na = ratings.count("NOT APPLICABLE")
    total = len([r for r in analysis_results if r.get("section") != "N/A"])

    summary_table = doc.add_table(rows=1, cols=2)
    summary_table.style = "Light Shading Accent 1"
    hdr = summary_table.rows[0].cells
    hdr[0].text = "Metric"
    hdr[1].text = "Count"
    for label, count in [("Sections Assessed", total),
                          ("Fully Compliant", fully),
                          ("Partially Compliant", partial),
                          ("Not Compliant", not_comp),
                          ("Not Applicable", na)]:
        row = summary_table.add_row().cells
        row[0].text = label
        row[1].text = str(count)

    doc.add_paragraph()
    doc.add_paragraph(
        f"The IEE report addresses {fully} of {total} applicable guideline sections fully, "
        f"{partial} partially, and {not_comp} not at all. "
        f"Key strengths and gaps are discussed in detail below."
    )

    # --- 2. Project Overview ---
    doc.add_heading("2. Project Overview", level=1)
    doc.add_paragraph(f"Report Name: {report_name}")
    doc.add_paragraph(f"Guidelines: Punjab EPA Oil & Gas Sectoral Guidelines (SG-15)")
    doc.add_paragraph(f"Facility Type: {facility_type}")
    doc.add_paragraph(
        "Note: The Punjab Oil & Gas Guidelines cover a range of activities including exploration, "
        "drilling, bulk storage, and LPG handling. The sections assessed below are those relevant "
        f"to a {facility_type}."
    )

    # --- 3. Section-by-Section Compliance ---
    doc.add_heading("3. Section-by-Section Compliance Analysis", level=1)

    for idx, result in enumerate(analysis_results, 1):
        section_name = result.get("section", "Unknown")
        if section_name == "N/A":
            continue

        rating = result.get("rating", "NOT ASSESSED")
        guideline_req = result.get("guideline_requirement", "")
        iee_coverage = result.get("iee_coverage", "")
        analysis_text = result.get("detailed_analysis", "")
        recommendations = result.get("recommendations", "")

        # Section heading
        doc.add_heading(f"3.{idx} {section_name}", level=2)

        # Rating badge
        p_rating = doc.add_paragraph()
        run = p_rating.add_run(f"Compliance Rating: {rating}")
        run.bold = True
        if rating == "FULLY COMPLIANT":
            run.font.color.rgb = RGBColor(0, 128, 0)
        elif rating == "PARTIALLY COMPLIANT":
            run.font.color.rgb = RGBColor(200, 150, 0)
        elif rating == "NOT COMPLIANT":
            run.font.color.rgb = RGBColor(200, 0, 0)
        else:
            run.font.color.rgb = RGBColor(100, 100, 100)

        # Guideline Requirement
        if guideline_req:
            p = doc.add_paragraph()
            run = p.add_run("Guideline Requirement: ")
            run.bold = True
            p.add_run(guideline_req[:500])

        # IEE Coverage
        if iee_coverage:
            p = doc.add_paragraph()
            run = p.add_run("IEE Coverage: ")
            run.bold = True
            p.add_run(iee_coverage[:500])

        # Detailed Analysis
        if analysis_text:
            p = doc.add_paragraph()
            run = p.add_run("Detailed Analysis:")
            run.bold = True
            doc.add_paragraph(analysis_text[:2000])

        # Recommendations
        if recommendations:
            p = doc.add_paragraph()
            run = p.add_run("Recommendations: ")
            run.bold = True
            run.font.color.rgb = RGBColor(180, 80, 0)
            p.add_run(recommendations[:500])

        doc.add_paragraph()  # spacer

    # --- 4. Excluded Sections ---
    if excluded_sections:
        doc.add_heading("4. Excluded Sections", level=1)
        doc.add_paragraph(
            "The following guideline sections are not applicable to this facility type "
            "and were excluded from compliance assessment:"
        )
        for sec_name, reason in excluded_sections:
            p = doc.add_paragraph()
            run = p.add_run(f"{sec_name}: ")
            run.bold = True
            p.add_run(reason)

    # --- 5. Summary of Gaps and Recommendations ---
    doc.add_heading("5. Summary of Gaps and Recommendations", level=1)

    gaps = [r for r in analysis_results if r.get("rating") in ("NOT COMPLIANT", "PARTIALLY COMPLIANT")]
    if gaps:
        doc.add_paragraph(f"The following {len(gaps)} areas require attention:")
        for g in gaps:
            p = doc.add_paragraph()
            run = p.add_run(f"  \u2022 {g.get('section', 'Unknown')}: ")
            run.bold = True
            rec = g.get("recommendations", "") or g.get("detailed_analysis", "")[:200]
            p.add_run(rec[:300])
    else:
        doc.add_paragraph("All applicable sections are fully compliant. No gaps identified.")

    # --- 6. Conclusion ---
    doc.add_heading("6. Conclusion", level=1)
    overall = "meets" if not_comp == 0 else "partially meets"
    doc.add_paragraph(
        f"Based on the detailed analysis above, the IEE Report for {report_name} {overall} "
        f"the requirements of the Punjab EPA Oil & Gas Sectoral Guidelines. "
        f"Out of {total} applicable sections assessed, {fully} are fully compliant, "
        f"{partial} are partially compliant, and {not_comp} are non-compliant. "
    )

    # Save to a unique temp path first, then replace
    import uuid
    temp_path = os.path.join(os.path.dirname(output_path), f"~{uuid.uuid4().hex}.tmp")
    doc.save(temp_path)
    # Try to replace the target
    if os.path.exists(output_path):
        try:
            os.remove(output_path)
        except PermissionError:
            pass
    try:
        os.rename(temp_path, output_path)
    except (PermissionError, OSError):
        pass  # temp file remains, but report was saved
    return output_path


# =====================================================
# MAIN
# =====================================================

def main():
    if len(sys.argv) < 2:
        print("Usage: python comprehensive_match.py <report_name>")
        print(f"Available: {', '.join(sorted(OIL_GAS_STORES.keys()))}")
        sys.exit(1)

    report_name = sys.argv[1]
    if report_name not in OIL_GAS_STORES:
        print(f"Unknown report: {report_name}")
        print(f"Available: {', '.join(sorted(OIL_GAS_STORES.keys()))}")
        sys.exit(1)

    vs_path = OIL_GAS_STORES[report_name]
    print(f"\n=== Comprehensive Analysis: {report_name} ===")
    print(f"Vectorstore: {vs_path}")

    # 1. Load vectorstore ONCE
    print("\nLoading vectorstore...")
    t0 = time.time()
    vs = FAISS.load_local(vs_path, embeddings, allow_dangerous_deserialization=True)
    print(f"  Loaded in {time.time()-t0:.1f}s")

    # 2. Load guidelines
    print("Loading guidelines...")
    sections = load_guidelines_sections(GUIDELINES_PATH)
    guidelines_doc = docx.Document(GUIDELINES_PATH)
    guidelines_full_text = "\n".join(p.text for p in guidelines_doc.paragraphs)
    print(f"  Loaded {len(guidelines_full_text)} chars")

    # 3. Classify report type and filter sections
    print("\nClassifying report type...")
    iee_sample = vs.similarity_search("overview introduction project description", k=4)
    iee_excerpts_for_classify = "\n\n".join(
        f"[Page {d.metadata.get('page', '?')}]\n{d.page_content[:600]}"
        for d in iee_sample
    )
    facility_type, applicable_names, excluded_sections = classify_report(report_name, iee_excerpts_for_classify)

    # Build the list of sections to analyze
    relevant_sections = []
    for sec_name, parent_h1 in ALL_GUIDELINE_SECTIONS:
        if sec_name in applicable_names:
            relevant_sections.append((sec_name, parent_h1))
        elif sec_name not in {e[0] for e in excluded_sections}:
            # If not in applicable and not in excluded, include it anyway (let LLM decide N/A)
            relevant_sections.append((sec_name, parent_h1))

    print(f"  Facility Type: {facility_type}")
    print(f"  Applicable sections: {len(relevant_sections)}")
    print(f"  Excluded sections: {len(excluded_sections)}")

    # 4. Extract section texts
    print("Extracting section texts...")
    section_texts = {}
    for section_name, parent_h1 in ALL_GUIDELINE_SECTIONS:
        text = get_section_text_v2(sections, section_name)
        if not text and parent_h1:
            text = get_section_text_v2(sections, parent_h1)
        section_texts[section_name] = (text or guidelines_full_text[:2000])[:2500]

    # 5. Analyze each applicable section
    print(f"\nAnalyzing {len(relevant_sections)} sections...")
    compliance_prompt = make_compliance_prompt(facility_type)
    chain = _make_chain(compliance_prompt)
    analysis_results = []

    for i, (section_name, parent_h1) in enumerate(relevant_sections):
        print(f"  [{i+1}/{len(relevant_sections)}] {section_name}...", end=" ", flush=True)
        t_start = time.time()

        guideline_text = section_texts.get(section_name, guidelines_full_text[:1500])

        # Search vectorstore (reuse loaded vs)
        try:
            vs_results = vs.similarity_search_with_score(guideline_text[:1500], k=8)
            iee_excerpts = "\n\n".join(
                f"[IEE Page {d.metadata.get('page', '?')} | Score: {score:.4f}]\n{d.page_content[:400]}"
                for j, (d, score) in enumerate(vs_results)
            )
        except Exception as e:
            iee_excerpts = f"[Error searching: {e}]"

        # LLM call with retry on empty/parse failure
        output = ""
        for attempt in range(5):
            try:
                llm_result = chain.invoke({
                    "section_id": section_name,
                    "guideline_text": guideline_text[:2000],
                    "iee_excerpts": iee_excerpts[:5000]
                })
                output = llm_result.content if hasattr(llm_result, 'content') else str(llm_result)
            except Exception as e:
                msg = str(e)
                retry_seconds = 0
                m = re.search(r"try again in (\d+)m(\d+(?:\.\d+)?)s", msg)
                if m:
                    retry_seconds = int(m.group(1)) * 60 + float(m.group(2))
                elif "429" in msg or "Rate limit" in msg:
                    retry_seconds = 60
                if retry_seconds > 0 and attempt < 4:
                    wait = min(retry_seconds + 5, 300)
                    print(f"\n  [Rate limited, waiting {wait:.0f}s...]", flush=True)
                    time.sleep(wait)
                    output = ""
                    continue
                output = f"Error: {type(e).__name__}: {e}"

            # Parse result — flexible matching
            result = {"section": section_name}
            field_text = {}
            current_field = None
            for line in output.split("\n"):
                ls = line.strip()
                if ls.startswith("Guideline Requirement:"):
                    current_field = "guideline_requirement"
                    field_text[current_field] = ls.split("Guideline Requirement:", 1)[-1].strip()
                elif ls.startswith("IEE Coverage:"):
                    current_field = "iee_coverage"
                    field_text[current_field] = ls.split("IEE Coverage:", 1)[-1].strip()
                elif "compliance rating" in ls.lower():
                    current_field = "rating"
                    rt = ls.split(":", 1)[-1].strip().upper() if ":" in ls else ls.upper()
                    for r in ["FULLY COMPLIANT", "PARTIALLY COMPLIANT", "NOT COMPLIANT", "NOT APPLICABLE"]:
                        if r in rt:
                            field_text[current_field] = r; break
                    if current_field not in field_text:
                        field_text[current_field] = rt
                elif "detailed analysis" in ls.lower() and ":" in ls:
                    current_field = "detailed_analysis"; field_text[current_field] = ""
                elif "recommendations" in ls.lower() and ":" in ls:
                    current_field = "recommendations"; field_text[current_field] = ls.split(":", 1)[-1].strip()
                elif current_field and ls:
                    field_text[current_field] = field_text.get(current_field, "") + "\n" + ls

            result.update(field_text)
            if "rating" not in result:
                result["rating"] = "NOT ASSESSED"
            if result["rating"] != "NOT ASSESSED" or attempt == 1:
                break
            time.sleep(1)

        analysis_results.append(result)
        print(f"{time.time()-t_start:.1f}s [{result.get('rating','?')}]")

    # 6. Generate document
    print("\nGenerating report document...")
    output_filename = f"Compliance_Report_{report_name.replace(' ', '_')}.docx"
    output_path = os.path.join(os.path.dirname(__file__), output_filename)
    # Remove old file if exists to avoid permission errors
    if os.path.exists(output_path):
        try:
            os.remove(output_path)
        except PermissionError:
            pass  # will be overwritten anyway
    create_comprehensive_report(report_name, facility_type, excluded_sections, analysis_results, output_path)

    print(f"\n{'='*60}")
    print(f"Report saved: {output_path}")
    print(f"{'='*60}")
    print("\nSummary:")
    for r in analysis_results:
        print(f"  {r.get('section', '?'):45s} | {r.get('rating', '?'):20s}")


if __name__ == "__main__":
    main()
