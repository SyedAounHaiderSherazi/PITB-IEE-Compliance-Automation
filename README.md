# IEE Compliance Automation System — Punjab Oil & Gas Sector

> **AI-powered regulatory compliance assessment system** for the Punjab Environmental Protection Agency (Punjab EPA), automating the evaluation of Initial Environmental Examination (IEE) reports against the **Final Revised Punjab Oil & Gas Sectoral Guidelines (SG-15)**.

Built during an internship at the **Punjab Information Technology Board (PITB)**, Government of Punjab, Pakistan.

---

## Table of Contents

- [Overview](#overview)
- [Problem Statement](#problem-statement)
- [Solution Architecture](#solution-architecture)
- [Key Features](#key-features)
- [Technologies Used](#technologies-used)
- [System Workflow](#system-workflow)
- [Project Structure](#project-structure)
- [Pipeline 1 — Document Ingestion & Embedding](#pipeline-1--document-ingestion--embedding)
- [Pipeline 2 — RAG Chatbot (Per-Company Q&A)](#pipeline-2--rag-chatbot-per-company-qa)
- [Pipeline 3 — Automated Compliance Report Generation](#pipeline-3--automated-compliance-report-generation)
- [Pipeline 4 — Cross-Company Report Matching](#pipeline-4--cross-company-report-matching)
- [Compliance Assessment Categories](#compliance-assessment-categories)
- [Facility Type Classification](#facility-type-classification)
- [Companies Assessed](#companies-assessed)
- [Generated Reports](#generated-reports)
- [Setup & Installation](#setup--installation)
- [Usage](#usage)
- [Challenges & Solutions](#challenges--solutions)
- [Impact](#impact)
- [Lessons Learned](#lessons-learned)
- [License](#license)

---

## Overview

Environmental compliance in Pakistan's oil and gas sector has traditionally been a **manual, time-consuming, and error-prone** process. Regulatory bodies review hundreds of pages of IEE reports against lengthy sectoral guidelines — a task that can take **days per facility** and is subject to human oversight inconsistencies.

This system automates the entire compliance assessment pipeline using **Retrieval-Augmented Generation (RAG)**, transforming weeks of manual regulatory review into a **scalable, consistent, and auditable** automated workflow. It processes IEE reports for **16 oil and gas facilities** across Punjab and generates structured, section-by-section compliance reports rated against the Punjab EPA's revised sectoral guidelines.

---

## Problem Statement

The **Punjab EPA** mandates that all oil and gas facilities operate in compliance with the **Oil & Gas Sectoral Guidelines (SG-15, Revised)**. Each facility submits an **Initial Environmental Examination (IEE) Report** — a comprehensive document covering environmental impact, mitigation measures, emergency response plans, monitoring protocols, and more.

### Challenges

| Challenge | Description |
|---|---|
| **Volume** | 16+ IEE reports, each 50–150 pages, totaling thousands of pages of technical content |
| **Complexity** | Guidelines contain 32+ sections across 5 major categories, with applicability varying by facility type |
| **Inconsistency** | Manual review leads to subjective interpretation and inconsistent ratings across reviewers |
| **Time** | Manual compliance assessment takes days per facility |
| **Multilingual Content** | Some IEE reports contain Urdu text, charts, and image-heavy pages that standard PDF parsers cannot extract |
| **Regulatory Updates** | The revised guidelines introduced new requirements, making historical comparisons difficult |

---

## Solution Architecture

The system implements a **4-pipeline architecture** powered by RAG (Retrieval-Augmented Generation):

```
┌─────────────────────────────────────────────────────────────────────┐
│                        INPUT LAYER                                  │
│  ┌──────────────────┐    ┌──────────────────────────────────────┐   │
│  │  16 IEE Reports  │    │  Punjab EPA Oil & Gas Guidelines     │   │
│  │  (PDF Format)    │    │  (Word Document - SG-15, Revised)    │   │
│  └────────┬─────────┘    └──────────────┬───────────────────────┘   │
│           │                             │                           │
├───────────▼─────────────────────────────▼───────────────────────────┤
│                    PROCESSING LAYER                                 │
│                                                                     │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │  Pipeline 1: Document Ingestion & Vector Embedding          │   │
│  │  ┌─────────┐  ┌──────────┐  ┌─────────┐  ┌──────────────┐  │   │
│  │  │  PyPDF  │  │ Tesseract│  │ Qwen VL │  │  HuggingFace │  │   │
│  │  │ Loader  │→ │   OCR    │→ │ Vision  │→ │  Embeddings  │  │   │
│  │  │         │  │          │  │  Model  │  │  (BGE-Large)  │  │   │
│  │  └─────────┘  └──────────┘  └─────────┘  └──────┬───────┘  │   │
│  │                                                  │          │   │
│  │                                        ┌─────────▼────────┐ │   │
│  │                                        │  FAISS Vectorstores│ │   │
│  │                                        │  (16 per company) │ │   │
│  │                                        └──────────────────┘ │   │
│  └──────────────────────────────────────────────────────────────┘   │
│                                                                     │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │  Pipeline 2: Per-Company RAG Chatbot                        │   │
│  │  Query → History-Aware Retriever → Cross-Encoder Reranker   │   │
│  │         → Groq Llama 3.1 8B → Conversational Response       │   │
│  └──────────────────────────────────────────────────────────────┘   │
│                                                                     │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │  Pipeline 3: Automated Compliance Assessment (MAIN)         │   │
│  │  Guidelines → Facility Classification → Section-by-Section  │   │
│  │  Analysis → LLM Assessment → Structured Word Report (.docx) │   │
│  └──────────────────────────────────────────────────────────────┘   │
│                                                                     │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │  Pipeline 4: Cross-Company Report Matching                  │   │
│  │  Query Document → Search All 16 Vectorstores → Rank → LLM   │   │
│  │  Justification → Matching_Report.docx                       │   │
│  └──────────────────────────────────────────────────────────────┘   │
│                                                                     │
├─────────────────────────────────────────────────────────────────────┤
│                       OUTPUT LAYER                                   │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │  16 Compliance Reports (.docx)                              │   │
│  │  • Executive Summary with compliance statistics             │   │
│  │  • Section-by-section analysis (32 guidelines)              │   │
│  │  • Color-coded ratings (Green/Yellow/Red)                   │   │
│  │  • Gap analysis and actionable recommendations             │   │
│  └──────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Key Features

### 1. Intelligent Document Processing
- **Multi-strategy PDF ingestion**: Standard text extraction, Tesseract OCR for image-heavy pages, and Qwen 2.5 VL vision model for chart/table extraction
- **Multilingual support**: Handles both English and Urdu content within the same document
- **Semantic chunking**: Recursive character text splitting with configurable chunk sizes and overlap for optimal retrieval

### 2. Facility-Type-Aware Assessment
The system automatically classifies each facility into its type and adjusts the compliance evaluation accordingly:

| Facility Type | Auto-Excluded Sections |
|---|---|
| **LPG Storage & Filling Plant** | Drilling operations, seismic surveys, well abandonment, pipeline routing, etc. |
| **Petrol Station / Fuel Retail Outlet** | Upstream exploration, drilling, transmission pipeline sections |
| **Oil & Gas Transmission / Pipeline** | Local storage filling, retail dispensing sections |
| **Unrecognized Facility** | No exclusions (conservative full assessment) |

### 3. Section-by-Section Compliance Analysis
Each of the **32 guideline sections** across **5 major categories** is individually assessed against the IEE report content, producing:
- **Compliance Rating**: FULLY COMPLIANT / PARTIALLY COMPLIANT / NOT COMPLIANT / NOT APPLICABLE
- **Guideline Requirement**: What the regulation mandates
- **IEE Coverage**: What the report actually contains
- **Detailed Analysis**: Strengths and weaknesses
- **Recommendations**: Specific steps for improvement

### 4. Robust Rate Limit Handling
Implements intelligent retry logic for Groq API rate limits:
- Parses API error messages to extract wait times
- Exponential backoff with configurable maximum wait (300s)
- Automatic retry up to 5 attempts per request

### 5. Contextual Compression & Reranking
The RAG pipeline uses a multi-stage retrieval process:
- **MMR (Maximal Marginal Relevance)** search for diversity
- **Cross-Encoder Reranking** (ms-marco-MiniLM-L-6-v2) for precision
- **History-Aware Query Rewriting** for conversational context

---

## Technologies Used

### AI / Machine Learning

| Technology | Purpose |
|---|---|
| **Llama 3.1 8B Instant** (Groq) | Primary LLM for compliance analysis and report generation |
| **Llama 3.3 70B Versatile** (Groq) | Higher-capability LLM for complex analysis tasks |
| **Qwen 2.5 VL 7B** (Ollama, local) | Vision-language model for chart/table extraction from PDF images |
| **BAAI/bge-large-en-v1.5** | Primary embedding model for semantic vector representation |
| **all-MiniLM-L6-v2** | Lightweight embedding model for testing |
| **ms-marco-MiniLM-L-6-v2** | Cross-encoder for document reranking |
| **FAISS** (faiss-cpu) | High-performance vector similarity search |
| **LangChain** | LLM orchestration, document loading, RAG chains |

### Document Processing

| Technology | Purpose |
|---|---|
| **PyPDFLoader** | Standard PDF text extraction |
| **PyMuPDFLoader** | Alternative PDF loader for hybrid processing |
| **Tesseract OCR** | Optical character recognition for image-based pages |
| **pdf2image + Poppler** | PDF page-to-image conversion for OCR pipeline |
| **python-docx** | Word document creation and parsing |

### Infrastructure

| Technology | Purpose |
|---|---|
| **Groq Cloud API** | Ultra-fast LLM inference |
| **Ollama** | Local LLM hosting for vision model |
| **HuggingFace Hub** | Pre-trained model distribution |

---

## System Workflow

### End-to-End Pipeline

```
Step 1: INGEST
   Each company's IEE Report (PDF) is loaded, split into semantic chunks,
   embedded using BAAI/bge-large-en-v1.5, and stored in a FAISS vectorstore.
   → 16 vectorstores, one per company

Step 2: CLASSIFY
   The system sends the company name and context to the LLM to auto-classify
   the facility type (LPG Plant, Petrol Station, Gas Pipeline, etc.).
   → Determines which guideline sections apply vs. are excluded

Step 3: RETRIEVE
   For each applicable guideline section, the system performs similarity search
   against the company's vectorstore to find the most relevant IEE excerpts.
   → Contextual compression + cross-encoder reranking

Step 4: ASSESS
   The LLM receives both the guideline requirement and the relevant IEE
   content, then produces a structured compliance assessment.
   → Rating + Analysis + Recommendations per section

Step 5: REPORT
   All section assessments are compiled into a professional Word document
   with color-coded ratings, executive summary, and gap analysis.
   → Compliance_Report_<CompanyName>.docx
```

---

## Project Structure

```
IEE-Compliance-Automation/
│
├── README.md
├── .env                                      # Groq API key configuration
│
├── ── Guidelines ──
│   └── final Revised Punjab Oil & Gas Guidelines.docx
│
├── ── IEE Reports (Source PDFs) ──
│   ├── IEE Report Al Mir Qasim.pdf
│   ├── IEE Report Azam LPG.pdf
│   ├── IEE Report Diamond LPG.pdf
│   ├── IEE Report Gasco.pdf
│   ├── IEE Report Haji Shabbir.pdf
│   ├── IEE Report Hunjra.pdf
│   ├── IEE Report Johar Petrol.pdf
│   ├── IEE Report KSM LPG.pdf
│   ├── IEE REPORT PURE GAS.pdf
│   ├── IEE Reprot KTH.pdf
│   ├── IEE Reprot Pasrur.pdf
│   ├── Sialkot LPG IEE Report.pdf
│   ├── Skyline.pdf
│   ├── Turbo Fill.pdf
│   └── LPG Report Energix.pdf
│
├── ── Embedding Scripts ──
│   ├── embed.py                               # Diamond LPG embedding
│   ├── embedAlMirQasim.py                     # Al Mir Qasim embedding
│   ├── embedAzamLPG.py                        # Azam LPG embedding
│   ├── EmbedDiamond.py                        # Diamond LPG (alternate)
│   ├── EmbedEnergix.py                        # Energix embedding
│   ├── embedGASCO.py                          # GASCO (Hybrid OCR + Vision)
│   ├── embhaji.py                             # Haji Shabbir embedding
│   ├── EmbedHunjra.py                         # Hunjra embedding
│   ├── EmbedJohar.py                          # Johar Petrol embedding
│   ├── EmbedKSM.py                            # KSM LPG embedding
│   ├── embedKTH.py                            # KTH embedding
│   ├── EmbedPasroor.py                        # Pasrur embedding
│   ├── EmbedPureGas.py                        # Pure Gas embedding
│   ├── EmbedSialkot.py                        # Sialkot LPG embedding
│   ├── EmbedSkyline.py                        # Skyline embedding
│   ├── EmbedTurboFill.py                      # Turbo Fill embedding
│   ├── embedLandForm.py                       # Hybrid embedder (test)
│   └── landformEMBtest.py                     # Qwen VL vision test
│
├── ── RAG Chatbots (Per-Company) ──
│   ├── AlMirQasim.py
│   ├── DiamondLPG.py
│   ├── Energix.py
│   ├── GASCO.py
│   ├── haji.py
│   ├── Hunra.py
│   ├── johar.py
│   ├── ksm.py
│   ├── KTH.py
│   ├── lpg.py
│   ├── Pasroor.py
│   ├── puregas.py
│   ├── Sialkot.py
│   ├── Skyline.py
│   └── TurboFill.py
│
├── ── Core Analysis Scripts ──
│   ├── comprehensive_match.py                 # Main compliance report generator
│   ├── generate_report.py                     # Cross-company matching tool
│   └── match_report.py                        # Simple matching (console)
│
├── ── Debug / Diagnostic Scripts ──
│   ├── check_70b.py
│   ├── check_8b_limit.py
│   ├── check_8b_real.py
│   ├── check_limits.py
│   ├── debug_llm.py
│   └── debug_vs.py
│
├── ── FAISS Vectorstores ──
│   ├── AlMirQasim_vectorstore/    (index.faiss, index.pkl)
│   ├── AzamLPG_vectorstore/       (index.faiss, index.pkl)
│   ├── DiamondLPG_vectorstore/    (index.faiss, index.pkl)
│   ├── Energix_vectorstore/       (index.faiss, index.pkl)
│   ├── GASCO_vectorstore/         (index.faiss, index.pkl)
│   ├── Haji_vectorstore/          (index.faiss, index.pkl)
│   ├── Hunjra_vectorstore/        (index.faiss, index.pkl)
│   ├── Johar_vectorstore/         (index.faiss, index.pkl)
│   ├── KSMLPG_vectorstore/        (index.faiss, index.pkl)
│   ├── KTH_vectorstore/           (index.faiss, index.pkl)
│   ├── LPG_vectorstore/           (index.faiss, index.pkl)
│   ├── Pasroor_vectorstore/       (index.faiss, index.pkl)
│   ├── PUREGAS_vectorstore/       (index.faiss, index.pkl)
│   ├── Sialkot_vectorstore/       (index.faiss, index.pkl)
│   ├── Skyline_vectorstore/       (index.faiss, index.pkl)
│   └── TurboFill_vectorstore/     (index.faiss, index.pkl)
│
├── ── Extracted Page Images (for OCR/Vision) ──
│   ├── AL_MIR_QASIM_images/
│   └── GASCO_images/
│
└── ── Generated Compliance Reports ──
    ├── Compliance_Report_Al_Mir_Qasim.docx
    ├── Compliance_Report_Azam_LPG.docx
    ├── Compliance_Report_Diamond_LPG.docx
    ├── Compliance_Report_Energix.docx
    ├── Compliance_Report_GASCO.docx
    ├── Compliance_Report_Haji_Shabbir.docx
    ├── Compliance_Report_Hunjra.docx
    ├── Compliance_Report_Johar_Petrol.docx
    ├── Compliance_Report_KSM_LPG.docx
    ├── Compliance_Report_KTH.docx
    ├── Compliance_Report_LPG.docx
    ├── Compliance_Report_Pasrur.docx
    ├── Compliance_Report_Pure_Gas.docx
    ├── Compliance_Report_Sialkot.docx
    ├── Compliance_Report_Skyline.docx
    ├── Compliance_Report_Turbo_Fill.docx
    └── Matching_Report.docx
```

---

## Pipeline 1 — Document Ingestion & Embedding

Each IEE report PDF goes through a **multi-stage ingestion pipeline**:

### Standard Text Extraction
```python
# Load PDF → Split into chunks → Embed → Store in FAISS
loader = PyPDFLoader(pdf_path)
docs = loader.load()
splitter = RecursiveCharacterTextSplitter(chunk_size=2000, chunk_overlap=200)
chunks = splitter.split_documents(docs)
embeddings = HuggingFaceEmbeddings(model_name="BAAI/bge-large-en-v1.5")
vectorstore = FAISS.from_documents(chunks, embeddings)
vectorstore.save_local(vectorstore_path)
```

### Hybrid Extraction (Image-Heavy Pages)
For reports like GASCO that contain scanned pages, charts, and tables:

```
PDF Page
  → pdf2image (convert to PNG)
  → Tesseract OCR (extract text from scanned pages)
  → Qwen 2.5 VL (extract structured data from charts/tables)
  → Merge with text-extracted content
  → Embed and store in FAISS
```

### Embedding Models

| Model | Dimension | Use Case |
|---|---|---|
| `BAAI/bge-large-en-v1.5` | 1024 | Primary production embeddings |
| `all-MiniLM-L6-v2` | 384 | Lightweight testing |

---

## Pipeline 2 — RAG Chatbot (Per-Company Q&A)

Each company has an interactive terminal-based chatbot for exploring its IEE report:

```
┌──────────────┐     ┌─────────────────────┐     ┌──────────────────┐
│  User Query  │────▶│  History-Aware       │────▶│  Contextual      │
│  (Terminal)  │     │  Retriever           │     │  Compression     │
│              │     │  (Query Rewriting)   │     │  Retriever       │
└──────────────┘     └─────────────────────┘     └────────┬─────────┘
                                                          │
                                                          ▼
┌──────────────┐     ┌─────────────────────┐     ┌──────────────────┐
│  Response    │◀────│  Groq Llama 3.1 8B  │◀────│  Cross-Encoder   │
│  (Terminal)  │     │  (Answer Generation) │     │  Reranker        │
└──────────────┘     └─────────────────────┘     └──────────────────┘
```

**Retrieval Configuration:**
- Base retriever: MMR (Maximal Marginal Relevance) with k=6
- Reranker: `cross-encoder/ms-marco-MiniLM-L-6-v2`, top_k=3–5
- LLM: `llama-3.1-8b-instant` via Groq API
- Conversation memory: ConversationBufferWindowMemory (k=5)

---

## Pipeline 3 — Automated Compliance Report Generation

The **core pipeline** (`comprehensive_match.py`) — a 700+ line script that automates the entire compliance assessment:

### Step-by-Step Process

```
1. LOAD RESOURCES
   ├── Load company's FAISS vectorstore
   ├── Parse Punjab Oil & Gas Guidelines (.docx)
   └── Extract all 32 guideline sections

2. CLASSIFY FACILITY
   ├── Send company name + context to LLM
   ├── LLM identifies: LPG Plant / Petrol Station / Pipeline / Other
   └── Apply facility-specific exclusion rules

3. FOR EACH APPLICABLE SECTION:
   ├── 3a. Extract guideline text from parsed .docx
   ├── 3b. Similarity search vectorstore (k=6)
   ├── 3c. Rerank results with cross-encoder (top_k=3)
   ├── 3d. Send (guideline + IEE excerpts) to LLM
   └── 3e. Parse structured output:
         ├── Rating: FULLY COMPLIANT | PARTIALLY COMPLIANT | NOT COMPLIANT | N/A
         ├── Detailed Analysis
         └── Recommendations

4. GENERATE REPORT (.docx)
   ├── Title Page
   ├── Executive Summary (compliance statistics)
   ├── Project Overview
   ├── Section-by-Section Analysis (color-coded)
   ├── Excluded Sections (with reasons)
   ├── Summary of Gaps
   ├── Recommendations
   └── Conclusion

5. SAVE
   └── Compliance_Report_<CompanyName>.docx
```

### Compliance Rating System

| Rating | Color | Meaning |
|---|---|---|
| **FULLY COMPLIANT** | 🟢 Green | IEE report fully addresses the guideline requirement |
| **PARTIALLY COMPLIANT** | 🟡 Yellow | IEE report partially addresses the requirement; gaps exist |
| **NOT COMPLIANT** | 🔴 Red | IEE report does not address the requirement |
| **NOT APPLICABLE** | ⚪ Gray | Section excluded based on facility type |

---

## Pipeline 4 — Cross-Company Report Matching

A utility pipeline that takes any document and identifies which company's IEE report is most similar:

1. Load query document (PDF/DOCX)
2. Embed and search against all 16 company vectorstores
3. Rank by average similarity distance
4. LLM justifies ACCEPTED/REJECTED for each match
5. Generates `Matching_Report.docx` with analysis

---

## Compliance Assessment Categories

The **Punjab EPA Oil & Gas Sectoral Guidelines (SG-15)** contain 32 sections across 5 major categories:

### Category 1: Introduction
- 1.1 Scope of Guidelines
- 1.2 Applicability
- 1.3 Regulatory Framework

### Category 2: Project Profile
- 2.1 Project Description
- 2.2 Environmental Setting
- 2.3 Bulk Oil Storage Depots
- 2.4 Oil & Gas Processing Facilities

### Category 3: Impacts and Mitigation Measures
- 3.1 Air Quality & Emissions
- 3.2 Water Resources
- 3.3 Noise & Vibration
- 3.4 Land Use & Soil
- 3.5 Biodiversity & Ecology
- 3.6 Solid Waste Management
- 3.7 Hazardous Waste
- 3.8 Traffic & Transportation
- 3.9 Socio-Economic Impacts
- 3.10 Cultural Heritage
- 3.11 Visual & Landscape Impact
- 3.12 Climate Change
- 3.13 Cumulative Impacts
- 3.14 Decommissioning & Abandonment
- 3.15 LPG Storage and Handling
- 3.16 Petroleum Refining & Distribution
- 3.17 Pipeline Construction
- 3.18 Drilling Operations

### Category 4: Emergency Response and Spill Control
- 4.1 Emergency Response Plan
- 4.2 Spill Prevention & Control
- 4.3 Fire Protection
- 4.4 Medical Emergency

### Category 5: Monitoring and Reporting
- 5.1 Environmental Monitoring Program
- 5.2 Compliance Monitoring
- 5.3 Reporting Requirements
- 5.4 Public Disclosure
- 5.5 Record Keeping

---

## Facility Type Classification

The system auto-classifies facilities and applies intelligent section exclusions:

### LPG Storage & Filling Plant
**Excluded sections:** Drilling operations, seismic surveys, well abandonment, pipeline routing, refinery-specific requirements, upstream exploration activities.

### Petrol Station / Fuel Retail Outlet
**Excluded sections:** Upstream exploration, drilling, large-scale transmission pipeline, refinery operations.

### Oil & Gas Transmission / Pipeline
**Excluded sections:** Local retail dispensing, small-scale storage filling, service station operations.

---

## Companies Assessed

| # | Company | Type | Report Pages | Vectorstore |
|---|---|---|---|---|
| 1 | **Al Mir Qasim** | LPG Storage & Filling | ~120+ | `AlMirQasim_vectorstore` |
| 2 | **Azam LPG** | LPG Storage & Filling | ~80+ | `AzamLPG_vectorstore` |
| 3 | **Diamond LPG** | LPG Storage & Filling | ~90+ | `DiamondLPG_vectorstore` |
| 4 | **Energix** | LPG Storage & Filling | ~70+ | `Energix_vectorstore` |
| 5 | **GASCO** | Gas Transmission | ~85+ | `GASCO_vectorstore` |
| 6 | **Haji Shabbir** | LPG Storage & Filling | ~60+ | `Haji_vectorstore` |
| 7 | **Hunjra** | LPG Storage & Filling | ~70+ | `Hunjra_vectorstore` |
| 8 | **Johar Petrol** | Petrol Station | ~50+ | `Johar_vectorstore` |
| 9 | **KSM LPG** | LPG Storage & Filling | ~80+ | `KSMLPG_vectorstore` |
| 10 | **KTH** | Oil & Gas Facility | ~60+ | `KTH_vectorstore` |
| 11 | **LPG (Diamond)** | LPG Storage & Filling | ~70+ | `LPG_vectorstore` |
| 12 | **Pasrur** | Oil & Gas Facility | ~50+ | `Pasroor_vectorstore` |
| 13 | **Pure Gas** | LPG Storage & Filling | ~60+ | `PUREGAS_vectorstore` |
| 14 | **Sialkot LPG** | LPG Storage & Filling | ~70+ | `Sialkot_vectorstore` |
| 15 | **Skyline** | LPG Storage & Filling | ~80+ | `Skyline_vectorstore` |
| 16 | **Turbo Fill** | LPG Storage & Filling | ~60+ | `TurboFill_vectorstore` |

---

## Generated Reports

The system has successfully generated **16 compliance reports** (one per company):

| Report | File |
|---|---|
| Al Mir Qasim | `Compliance_Report_Al_Mir_Qasim.docx` |
| Azam LPG | `Compliance_Report_Azam_LPG.docx` |
| Diamond LPG | `Compliance_Report_Diamond_LPG.docx` |
| Energix | `Compliance_Report_Energix.docx` |
| GASCO | `Compliance_Report_GASCO.docx` |
| Haji Shabbir | `Compliance_Report_Haji_Shabbir.docx` |
| Hunjra | `Compliance_Report_Hunjra.docx` |
| Johar Petrol | `Compliance_Report_Johar_Petrol.docx` |
| KSM LPG | `Compliance_Report_KSM_LPG.docx` |
| KTH | `Compliance_Report_KTH.docx` |
| LPG | `Compliance_Report_LPG.docx` |
| Pasrur | `Compliance_Report_Pasrur.docx` |
| Pure Gas | `Compliance_Report_Pure_Gas.docx` |
| Sialkot | `Compliance_Report_Sialkot.docx` |
| Skyline | `Compliance_Report_Skyline.docx` |
| Turbo Fill | `Compliance_Report_Turbo_Fill.docx` |

---

## Setup & Installation

### Prerequisites

- **Python 3.10+**
- **Groq API Key** ([Get one here](https://console.groq.com))
- **Tesseract OCR** ([Install](https://github.com/tesseract-ocr/tesseract))
- **Poppler** ([Install](https://github.com/oschwartz10612/poppler-windows/releases)) (for PDF-to-image conversion)
- **Ollama** ([Install](https://ollama.ai)) (optional, for Qwen VL vision model)

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/IEE-Compliance-Automation.git
cd IEE-Compliance-Automation

# Create virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux/Mac

# Install dependencies
pip install langchain-core langchain-community langchain-huggingface langchain-groq langchain-classic
pip install faiss-cpu python-docx python-dotenv
pip install pytesseract pdf2image Pillow groq
```

### Configuration

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key_here
```

Update the following paths in the embedding scripts as needed:

```python
# Poppler path (for pdf2image)
POPPLER_PATH = r"C:\path\to\poppler\Library\bin"

# Tesseract path
TESSERACT_PATH = r"C:\path\to\tesseract.exe"
```

---

## Usage

### Step 1: Embed IEE Reports

```bash
# Embed a single company's report
python EmbedDiamond.py

# Or run the specific embedder
python embedGASCO.py        # For hybrid OCR extraction
python embedAlMirQasim.py   # Standard text extraction
```

### Step 2: Generate Compliance Reports

```bash
# Generate compliance report for a specific company
python comprehensive_match.py "Al Mir Qasim"
python comprehensive_match.py "GASCO"
python comprehensive_match.py "Diamond LPG"

# Batch generate for all companies
# (run each command sequentially)
python comprehensive_match.py "Al Mir Qasim"
python comprehensive_match.py "Azam LPG"
python comprehensive_match.py "Diamond LPG"
python comprehensive_match.py "Energix"
python comprehensive_match.py "GASCO"
python comprehensive_match.py "Haji Shabbir"
python comprehensive_match.py "Hunjra"
python comprehensive_match.py "Johar Petrol"
python comprehensive_match.py "KSM LPG"
python comprehensive_match.py "KTH"
python comprehensive_match.py "LPG"
python comprehensive_match.py "Pasroor"
python comprehensive_match.py "Pure Gas"
python comprehensive_match.py "Sialkot"
python comprehensive_match.py "Skyline"
python comprehensive_match.py "Turbo Fill"
```

### Step 3: Interactive Chatbot (Per-Company Q&A)

```bash
# Start a chatbot for a specific company
python DiamondLPG.py
python GASCO.py
python AlMirQasim.py

# Then type questions in the terminal:
#  You: What environmental mitigation measures are described in this report?
#  You: Does this report address spill prevention?
```

### Step 4: Cross-Company Matching

```bash
# Find which company's IEE report matches a query document
python generate_report.py path/to/query_document.pdf
```

---

## Challenges & Solutions

### Challenge 1: Multilingual Content (Urdu + English)
**Problem:** Several IEE reports contain Urdu text alongside English, which standard PDF text extractors cannot reliably process.

**Solution:** Implemented a **hybrid extraction pipeline** using Qwen 2.5 VL (Vision-Language Model) via Ollama, which can read and transcribe multilingual content from PDF page images.

### Challenge 2: Image-Heavy PDFs
**Problem:** Some IEE reports contain scanned pages, charts, and tables as images — invisible to text-based PDF parsers.

**Solution:** Built a **multi-stage extraction pipeline**: pdf2image → Tesseract OCR for scanned text → Qwen VL for structured chart data → merge with text-extracted content.

### Challenge 3: API Rate Limits
**Problem:** Groq's free-tier API imposes rate limits that cause failures during batch processing of 32+ guideline sections across 16 companies.

**Solution:** Implemented **intelligent retry logic** that parses API error messages to extract exact wait times, uses exponential backoff (max 300s), and retries up to 5 attempts per request.

### Challenge 4: Varying Report Quality
**Problem:** IEE reports vary significantly in structure, depth, and quality — some are 50 pages, others 150+; some are well-structured, others lack sections entirely.

**Solution:** The **facility-type-aware classification** system handles this gracefully, excluding irrelevant sections and focusing assessment only on applicable guidelines.

### Challenge 5: LLM Consistency
**Problem:** LLM outputs are non-deterministic, making compliance ratings potentially inconsistent across runs.

**Solution:** Structured output parsing with strict formatting constraints, combined with prompt engineering that enforces the 4-tier rating system and requires evidence-based justification.

---

## Impact

### Quantitative Impact
- **16 IEE reports** processed (totaling ~1,200+ pages of technical content)
- **32 guideline sections** assessed per report
- **512 individual compliance assessments** generated (16 × 32)
- **16 structured compliance reports** produced automatically
- Processing time reduced from **days to minutes** per facility

### Qualitative Impact
- **Consistency**: Uniform assessment criteria applied across all 16 facilities
- **Transparency**: Every rating is backed by specific IEE excerpts and guideline references
- **Actionability**: Each report includes specific, prioritized recommendations
- **Scalability**: System can process any new IEE report by simply adding it to the vectorstore
- **Auditability**: Structured output enables easy verification and comparison

### Government Value
- Demonstrates AI/ML application in **regulatory compliance automation**
- Provides a **replicable framework** for other environmental sectors
- Supports Punjab EPA's mission of **standardized environmental oversight**
- Reduces **reviewer workload** and enables focus on high-priority non-compliance

---

## Lessons Learned

1. **RAG is powerful for regulatory compliance** — the combination of semantic retrieval + LLM analysis produces far more accurate assessments than keyword matching or rule-based systems.

2. **Document ingestion is the hardest part** — real-world PDFs are messy (scanned pages, mixed languages, charts as images). A robust hybrid extraction pipeline is essential.

3. **Facility-type awareness matters** — applying all 32 sections to every facility type would produce misleading results. Intelligent classification and exclusion significantly improves accuracy.

4. **Rate limit handling is production-critical** — any system calling external APIs must have robust retry and backoff logic.

5. **LLMs need guardrails** — structured output parsing, strict formatting constraints, and evidence-based justification requirements are essential for reliable, auditable results.

---

## License

This project was developed as part of an internship at the **Punjab Information Technology Board (PITB)**, Government of Punjab, Pakistan.

---

## Acknowledgments

- **Punjab Information Technology Board (PITB)** for the internship opportunity and project supervision
- **Punjab Environmental Protection Agency (Punjab EPA)** for the regulatory framework and guidelines
- **Groq** for providing fast LLM inference infrastructure
- **HuggingFace** for pre-trained embedding and reranking models
- **Meta AI** for the Llama 3.1/3.3 model family
- **Alibaba Cloud** for the Qwen 2.5 VL vision-language model
