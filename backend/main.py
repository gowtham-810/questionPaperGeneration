"""
Question Paper Generator - FastAPI Backend
Main server with endpoints for PDF upload, question generation, and chat.
"""

import os
import sys
from datetime import datetime
from typing import Optional, List

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from rag.retriever import SyllabusRetriever
from rag.generator import QuestionGenerator

# ─── App Setup ────────────────────────────────────────────────
app = FastAPI(
    title="Question Paper Generator API",
    description="AI-powered Question Paper Generator using RAG + Llama-3",
    version="1.0.0",
)

# CORS - allow frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Global Instances ────────────────────────────────────────
retriever = SyllabusRetriever()
generator = QuestionGenerator()

# ─── Pydantic Models ─────────────────────────────────────────

class GenerateRequest(BaseModel):
    subject: str = "Computer Science"
    semester: str = "IV"
    department: str = "Computer Science & Engineering"
    total_marks: int = 60
    duration: str = "3 Hours"
    num_mcq: int = 10
    num_short: int = 5
    num_long: int = 3
    blooms_levels: str = "Remember, Understand, Apply, Analyze"
    difficulty: str = "Medium"
    university_name: str = "University Examination"
    exam_type: str = "End Semester Examination"
    topic_focus: Optional[str] = None


class ChatRequest(BaseModel):
    message: str
    chat_history: Optional[str] = ""


# ─── API Endpoints ───────────────────────────────────────────

@app.get("/")
async def root():
    """Health check endpoint."""
    return {
        "status": "online",
        "service": "Question Paper Generator API",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat(),
    }


@app.get("/stats")
async def get_stats():
    """Get system statistics."""
    stats = retriever.get_stats()
    return {
        "status": "success",
        **stats,
        "blooms_levels": generator.get_blooms_info(),
    }


@app.post("/upload")
async def upload_syllabus(file: UploadFile = File(...)):
    """
    Upload a syllabus PDF for RAG processing.
    The PDF will be loaded, chunked, embedded, and stored in ChromaDB.
    """
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are accepted")

    try:
        content = await file.read()
        result = retriever.ingest_uploaded_file(content, file.filename)
        return JSONResponse(content=result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing PDF: {str(e)}")


@app.post("/generate")
async def generate_question_paper(request: GenerateRequest):
    """
    Generate a complete question paper based on the uploaded syllabus.
    Uses RAG to retrieve relevant context and Llama-3 to generate questions.
    """
    # Check if we have documents
    if retriever.get_stats()["total_documents"] == 0:
        raise HTTPException(
            status_code=400,
            detail="No syllabus uploaded yet. Please upload a syllabus PDF first.",
        )

    # Build query for retrieval
    query = request.topic_focus if request.topic_focus else f"{request.subject} {request.department} syllabus topics"

    # Retrieve relevant context
    context = retriever.get_context_string(query, k=8)

    # Generate question paper
    result = generator.generate_question_paper(
        context=context,
        subject=request.subject,
        semester=request.semester,
        department=request.department,
        total_marks=request.total_marks,
        duration=request.duration,
        num_mcq=request.num_mcq,
        num_short=request.num_short,
        num_long=request.num_long,
        blooms_levels=request.blooms_levels,
        difficulty=request.difficulty,
        university_name=request.university_name,
        exam_type=request.exam_type,
    )

    return JSONResponse(content=result)


@app.post("/chat")
async def chat_with_assistant(request: ChatRequest):
    """
    Chat with the AI assistant about syllabus and question paper topics.
    Uses RAG context for informed responses.
    """
    # Retrieve relevant context for the chat message
    context = retriever.get_context_string(request.message, k=5)

    # Generate response
    result = generator.chat(
        question=request.message,
        context=context,
        chat_history=request.chat_history or "",
    )

    return JSONResponse(content=result)


@app.post("/clear")
async def clear_documents():
    """Clear all uploaded documents from the vector store."""
    result = retriever.clear_all()
    return JSONResponse(content=result)


@app.get("/blooms")
async def get_blooms_taxonomy():
    """Get Bloom's Taxonomy level descriptions."""
    return {
        "status": "success",
        "levels": generator.get_blooms_info(),
    }


# ─── Run Server ──────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn
    print("\n[START] Starting Question Paper Generator API...")
    print("[DOCS] API Docs: http://localhost:8000/docs")
    print("[WEB] Frontend: Open frontend/index.html in your browser\n")
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
