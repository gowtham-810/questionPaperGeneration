<div align="center">

# 🎓 QGen AI — Question Paper Generator

### AI-Powered Exam Paper Builder for College Faculty

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![LangChain](https://img.shields.io/badge/LangChain-RAG-1C3C3C?style=for-the-badge)](https://langchain.com)
[![Llama 3](https://img.shields.io/badge/Llama--3.3-70B-0467DF?style=for-the-badge&logo=meta&logoColor=white)](https://groq.com)
[![ChromaDB](https://img.shields.io/badge/ChromaDB-Vector_DB-FF6F00?style=for-the-badge)](https://www.trychroma.com)

*Upload a syllabus PDF → Configure exam settings → Get a fully formatted question paper with MCQs, short & long answer questions, all tagged with Bloom's Taxonomy levels.*

---

</div>

## 📑 Table of Contents

- [Features](#-features)
- [Architecture](#-architecture)
- [Tech Stack](#-tech-stack)
- [Project Structure](#-project-structure)
- [Prerequisites](#-prerequisites)
- [Installation & Setup](#-installation--setup)
- [Usage Guide](#-usage-guide)
- [API Reference](#-api-reference)
- [Bloom's Taxonomy](#-blooms-taxonomy)
- [Screenshots](#-screenshots)
- [Troubleshooting](#-troubleshooting)
- [Contributing](#-contributing)
- [License](#-license)

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 📄 **PDF Syllabus Upload** | Drag & drop or browse to upload syllabus PDFs for processing |
| 🤖 **RAG-Powered Generation** | Retrieval-Augmented Generation ensures questions are grounded in your syllabus |
| 📝 **MCQs (1 Mark)** | Multiple choice questions with 4 options and correct answer marked |
| ✍️ **Short Answers (2 Marks)** | Brief answer questions with expected answers |
| 📖 **Long Answers (10 Marks)** | Detailed essay-type questions with comprehensive expected answers |
| 🧠 **Bloom's Taxonomy** | Every question tagged with its cognitive level (Remember → Create) |
| 🏫 **College Format** | Professional university exam paper layout with header, sections & instructions |
| 💬 **AI Chat Assistant** | Interactive chatbot to discuss syllabus topics and get academic guidance |
| 🎯 **Configurable Difficulty** | Easy, Medium, Hard, or Mixed difficulty levels |
| 🖨️ **Print & Download** | Print-ready formatting and JSON download for generated papers |
| 🔍 **Topic Focus** | Optionally focus question generation on specific syllabus topics |
| 📊 **Knowledge Base Stats** | Track how many document chunks are indexed in the vector store |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                        FRONTEND (HTML/CSS/JS)                       │
│  ┌──────────┐  ┌──────────────────┐  ┌───────────────────────────┐ │
│  │  Upload   │  │  Paper Generator  │  │     AI Chat Assistant     │ │
│  │  Syllabus │  │  Configuration    │  │                           │ │
│  └─────┬─────┘  └────────┬─────────┘  └─────────────┬─────────────┘ │
└────────┼─────────────────┼───────────────────────────┼──────────────┘
         │ REST API        │ REST API                  │ REST API
         ▼                 ▼                           ▼
┌─────────────────────────────────────────────────────────────────────┐
│                     BACKEND (FastAPI + Python)                       │
│                                                                     │
│  ┌──────────────────── RAG PIPELINE ────────────────────────────┐   │
│  │                                                               │   │
│  │  ┌──────────┐   ┌──────────┐   ┌────────────┐               │   │
│  │  │  Loader   │──▶│ Splitter  │──▶│ Embeddings │               │   │
│  │  │ (PyPDF)   │   │ (Chunks)  │   │(MiniLM-L6) │               │   │
│  │  └──────────┘   └──────────┘   └──────┬─────┘               │   │
│  │                                        │                      │   │
│  │                                        ▼                      │   │
│  │  ┌──────────────┐   ┌─────────────────────────────┐          │   │
│  │  │  Retriever    │◀──│   ChromaDB (Vector Store)    │          │   │
│  │  │ (Similarity)  │   │   Persistent Embeddings DB   │          │   │
│  │  └───────┬──────┘   └─────────────────────────────┘          │   │
│  │          │                                                    │   │
│  │          ▼                                                    │   │
│  │  ┌──────────────────────────────────────────────────┐        │   │
│  │  │              Generator (Llama-3.3 70B)            │        │   │
│  │  │         via Groq API (Free Tier Available)        │        │   │
│  │  │                                                    │        │   │
│  │  │  Syllabus Context + Exam Config → Question Paper   │        │   │
│  │  └──────────────────────────────────────────────────┘        │   │
│  └───────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────┘
```

### How It Works

1. **Upload** — Faculty uploads a syllabus PDF
2. **Load & Split** — PDF is parsed and split into overlapping text chunks (1000 chars, 200 overlap)
3. **Embed** — Each chunk is converted to a 384-dimensional vector using `all-MiniLM-L6-v2`
4. **Store** — Vectors are stored in ChromaDB with metadata (source, page number)
5. **Retrieve** — When generating a paper, the most relevant chunks are retrieved via similarity search
6. **Generate** — Llama-3.3 70B uses the retrieved context + exam configuration to produce a structured question paper in JSON format
7. **Render** — The frontend renders the JSON into a professional, print-ready exam paper

---

## 🛠️ Tech Stack

### Backend
| Technology | Purpose |
|-----------|---------|
| **Python 3.10+** | Core language |
| **FastAPI** | REST API framework |
| **LangChain** | RAG pipeline orchestration |
| **Llama-3.3 70B** | Large Language Model (via Groq) |
| **Groq API** | Ultra-fast LLM inference (free tier) |
| **ChromaDB** | Vector database for embeddings |
| **Sentence-Transformers** | Text embedding generation |
| **PyPDF** | PDF document parsing |

### Frontend
| Technology | Purpose |
|-----------|---------|
| **HTML5** | Page structure |
| **CSS3** | Glassmorphism dark theme, animations |
| **Vanilla JavaScript** | Application logic, API calls |
| **Font Awesome** | Icons |
| **Google Fonts (Inter)** | Typography |

---

## 📂 Project Structure

```
question-paper-generator/
│
├── 📁 frontend/                    # Client-side application
│   ├── index.html                  # Main HTML page
│   ├── styles.css                  # Premium dark theme CSS
│   └── app.js                      # Frontend logic & API integration
│
├── 📁 backend/                     # Server-side application
│   ├── main.py                     # FastAPI server & API endpoints
│   ├── .env                        # Environment variables (API keys)
│   ├── requirements.txt            # Python dependencies
│   └── 📁 rag/                     # RAG pipeline modules
│       ├── __init__.py             # Package exports
│       ├── loader.py               # PDF document loader
│       ├── splitter.py             # Text chunking engine
│       ├── embeddings.py           # Vector embedding generator
│       ├── vector_store.py         # ChromaDB vector store manager
│       ├── retriever.py            # Retrieval orchestrator
│       └── generator.py            # Llama-3 question generator
│
├── 📁 data/                        # Data storage
│   ├── syllabus.pdf                # Sample/uploaded syllabus PDFs
│   └── 📁 chroma_db/              # ChromaDB persistent storage (auto-created)
│
└── README.md                       # This file
```

---

## 📋 Prerequisites

Before you begin, ensure you have the following installed:

- **Python 3.10+** — [Download Python](https://www.python.org/downloads/)
- **pip** — Python package manager (comes with Python)
- **Git** — (optional) For cloning the repository
- **Modern Web Browser** — Chrome, Firefox, Edge, etc.

---

## 🚀 Installation & Setup

### Step 1: Get a Free Groq API Key

1. Visit [https://console.groq.com/keys](https://console.groq.com/keys)
2. Sign up for a **free account**
3. Click **"Create API Key"**
4. Copy the generated key (starts with `gsk_...`)

### Step 2: Configure the API Key

Edit the file `backend/.env` and replace the placeholder:

```env
GROQ_API_KEY=gsk_your_actual_api_key_here
```

### Step 3: Install Python Dependencies

```bash
cd question-paper-generator/backend
pip install -r requirements.txt
```

> ⏳ First install may take 2-5 minutes (downloads the embedding model ~80MB)

### Step 4: Start the Backend Server

```bash
cd question-paper-generator/backend
python main.py
```

You should see:
```
🧠 Embedding model loaded: all-MiniLM-L6-v2
📦 Vector store initialized (empty)
🚀 Starting Question Paper Generator API...
📖 API Docs: http://localhost:8000/docs
```

### Step 5: Open the Frontend

Open `frontend/index.html` in your web browser:

- **Windows**: Double-click the file, or run:
  ```bash
  start frontend/index.html
  ```
- **macOS**: `open frontend/index.html`
- **Linux**: `xdg-open frontend/index.html`

The status indicator in the navbar should turn **green** (Connected).

---

## 📖 Usage Guide

### 1. Upload Syllabus

- Click the **Upload Syllabus** area in the sidebar (or drag & drop)
- Select a PDF file containing your course syllabus
- The system will automatically:
  - Extract text from all pages
  - Split into overlapping chunks
  - Generate vector embeddings
  - Store in ChromaDB

### 2. Configure Exam Settings

| Setting | Description | Default |
|---------|-------------|---------|
| University Name | Appears in paper header | Anna University |
| Department | Academic department | CSE |
| Subject | Course/subject name | Data Structures |
| Semester | Current semester | IV |
| Exam Type | End Sem / Mid Sem / Internal / Model | End Semester |
| Duration | Exam duration | 3 Hours |
| Difficulty | Easy / Medium / Hard / Mixed | Medium |
| Topic Focus | Focus on specific topics (optional) | All topics |

### 3. Set Question Distribution

| Type | Marks | Default Count |
|------|-------|---------------|
| MCQs | 1 mark each | 10 |
| Short Answer | 2 marks each | 5 |
| Long Answer | 10 marks each | 3 |

Total marks are auto-calculated.

### 4. Select Bloom's Levels

Check the cognitive levels you want covered:
- ✅ Remember — Recall facts and basic concepts
- ✅ Understand — Explain ideas, interpret, summarize
- ✅ Apply — Use information in new situations
- ✅ Analyze — Compare, contrast, examine connections
- ☐ Evaluate — Justify decisions, critique, assess
- ☐ Create — Produce original work, design solutions

### 5. Generate & Use

- Click **"Generate Question Paper"**
- Wait ~15-30 seconds for Llama-3 to generate
- The paper renders with full formatting
- Use 🖨️ **Print** or ⬇️ **Download** buttons

### 6. AI Chat Assistant

Switch to the **AI Assistant** tab to:
- Ask about syllabus topics
- Get question pattern suggestions
- Discuss Bloom's taxonomy classification
- Get exam preparation strategies

---

## 📡 API Reference

The backend runs at `http://localhost:8000`. Interactive docs at `/docs`.

### `GET /` — Health Check
```json
{ "status": "online", "service": "Question Paper Generator API", "version": "1.0.0" }
```

### `GET /stats` — System Statistics
```json
{ "status": "success", "total_documents": 42, "blooms_levels": { ... } }
```

### `POST /upload` — Upload Syllabus PDF
- **Content-Type**: `multipart/form-data`
- **Body**: `file` (PDF)
```json
{ "status": "success", "pages_loaded": 12, "chunks_created": 45, "total_in_store": 45 }
```

### `POST /generate` — Generate Question Paper
- **Content-Type**: `application/json`
- **Body**:
```json
{
  "subject": "Data Structures",
  "semester": "IV",
  "department": "Computer Science & Engineering",
  "total_marks": 50,
  "duration": "3 Hours",
  "num_mcq": 10,
  "num_short": 5,
  "num_long": 3,
  "blooms_levels": "Remember, Understand, Apply, Analyze",
  "difficulty": "Medium",
  "university_name": "Anna University",
  "exam_type": "End Semester Examination",
  "topic_focus": "Trees and Sorting"
}
```

### `POST /chat` — Chat with AI Assistant
```json
{ "message": "What topics should I cover for Unit 3?", "chat_history": "" }
```

### `POST /clear` — Clear Vector Store
```json
{ "status": "success", "message": "All documents cleared" }
```

### `GET /blooms` — Bloom's Taxonomy Info
```json
{ "status": "success", "levels": { "remember": "Recall facts...", ... } }
```

---

## 🧠 Bloom's Taxonomy

The generator classifies every question according to **Bloom's Revised Taxonomy** (2001):

```
        ┌─────────┐
       │  CREATE   │  → Design, construct, produce
      ├───────────┤
     │  EVALUATE   │  → Justify, critique, assess
    ├─────────────┤
   │   ANALYZE     │  → Compare, contrast, examine
  ├───────────────┤
 │    APPLY        │  → Solve, implement, use
├─────────────────┤
│   UNDERSTAND     │  → Explain, interpret, summarize
├─────────────────┤
│    REMEMBER      │  → Recall, list, define
└─────────────────┘
    Higher Order ↑
    Lower Order  ↓
```

---

## 🔧 Troubleshooting

| Issue | Solution |
|-------|----------|
| **Status shows "Offline"** | Ensure the backend is running (`python main.py`) |
| **"GROQ_API_KEY not set"** | Add your key to `backend/.env` |
| **Import errors** | Run `pip install -r requirements.txt` |
| **Upload fails** | Check file is a valid PDF and server is running |
| **Slow generation** | Normal — Llama-3 70B takes 15-30s. Groq free tier has rate limits |
| **JSON parse error** | Retry generation — LLM occasionally produces malformed JSON |
| **Port 8000 in use** | Change port in `main.py`: `uvicorn.run(app, port=8001)` |
| **ChromaDB errors** | Delete `data/chroma_db/` folder and re-upload syllabus |

---

## 🤝 Contributing

Contributions are welcome! Here's how:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Ideas for Contribution
- [ ] Add HTML/PDF export for question papers
- [ ] Support for multiple syllabus PDFs with subject tagging
- [ ] Question bank management system
- [ ] Integration with university LMS platforms
- [ ] Support for diagram-based questions
- [ ] Multi-language support
- [ ] Answer key generation as separate document

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

---

<div align="center">

**Built with ❤️ for College Faculty**

*Making exam paper creation smarter, faster, and more consistent with AI.*

</div>
