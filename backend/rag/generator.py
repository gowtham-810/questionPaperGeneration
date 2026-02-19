"""
Question Generator Module
Uses Llama-3 via Groq API to generate exam questions based on retrieved syllabus context.
Supports MCQs, Short Answer (2 marks), Long Answer (10 marks), and Bloom's Taxonomy levels.
"""

import os
import json
import re
from typing import Dict, Optional
from langchain_groq import ChatGroq
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
from dotenv import load_dotenv

load_dotenv()


class QuestionGenerator:
    """
    Generates college exam questions using Llama-3 LLM with RAG context.
    Supports Bloom's Taxonomy classification and multiple question formats.
    """

    BLOOMS_LEVELS = {
        "remember": "Recall facts, terms, basic concepts, or answers",
        "understand": "Explain ideas or concepts, interpret, summarize",
        "apply": "Use information in new situations, solve problems",
        "analyze": "Draw connections among ideas, compare, contrast, examine",
        "evaluate": "Justify a stand or decision, critique, assess",
        "create": "Produce new or original work, design, construct",
    }

    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY", "")
        if not api_key:
            print("[WARN] GROQ_API_KEY not set. Please set it in .env file or environment.")
            print("   Get your free API key at: https://console.groq.com/keys")

        self.llm = ChatGroq(
            model_name="llama-3.3-70b-versatile",
            temperature=0.7,
            max_tokens=4096,
            groq_api_key=api_key,
        )

        self._setup_prompts()

    def _setup_prompts(self):
        """Initialize all prompt templates."""

        self.question_paper_prompt = PromptTemplate(
            input_variables=[
                "context", "subject", "semester", "department",
                "total_marks", "duration", "num_mcq", "num_short",
                "num_long", "blooms_levels", "difficulty",
                "university_name", "exam_type"
            ],
            template="""You are an expert college professor creating a formal university examination question paper.

SYLLABUS CONTEXT:
{context}

EXAM DETAILS:
- University: {university_name}
- Department: {department}
- Subject: {subject}
- Semester: {semester}
- Exam Type: {exam_type}
- Total Marks: {total_marks}
- Duration: {duration}
- Difficulty: {difficulty}

BLOOM'S TAXONOMY LEVELS TO COVER: {blooms_levels}

QUESTION DISTRIBUTION:
- MCQs (1 mark each): {num_mcq} questions
- Short Answer (2 marks each): {num_short} questions
- Long Answer (10 marks each): {num_long} questions

INSTRUCTIONS FOR QUESTION GENERATION:
1. Generate questions ONLY from the provided syllabus context
2. Each question must be tagged with its Bloom's Taxonomy level
3. Distribute questions across different topics from the syllabus
4. MCQs must have exactly 4 options (A, B, C, D) with the correct answer marked
5. Short answer questions should require brief explanations (2-3 sentences)
6. Long answer questions should require detailed explanations with examples
7. Include a mix of the specified Bloom's levels across all question types
8. Make questions appropriate for college-level students
9. Ensure questions are clear, unambiguous, and academically rigorous

Generate the question paper in the following JSON format:
{{
    "paper_header": {{
        "university": "{university_name}",
        "department": "{department}",
        "subject": "{subject}",
        "semester": "{semester}",
        "exam_type": "{exam_type}",
        "total_marks": {total_marks},
        "duration": "{duration}"
    }},
    "sections": [
        {{
            "section_name": "Section A - Multiple Choice Questions",
            "marks_per_question": 1,
            "instructions": "Choose the correct answer for each question.",
            "questions": [
                {{
                    "q_no": 1,
                    "question": "...",
                    "options": {{
                        "A": "...",
                        "B": "...",
                        "C": "...",
                        "D": "..."
                    }},
                    "correct_answer": "A",
                    "blooms_level": "Remember",
                    "topic": "..."
                }}
            ]
        }},
        {{
            "section_name": "Section B - Short Answer Questions (2 Marks)",
            "marks_per_question": 2,
            "instructions": "Answer the following questions briefly (2-3 sentences each).",
            "questions": [
                {{
                    "q_no": 1,
                    "question": "...",
                    "expected_answer": "...",
                    "blooms_level": "Understand",
                    "topic": "..."
                }}
            ]
        }},
        {{
            "section_name": "Section C - Long Answer Questions (10 Marks)",
            "marks_per_question": 10,
            "instructions": "Answer the following questions in detail with examples where applicable.",
            "questions": [
                {{
                    "q_no": 1,
                    "question": "...",
                    "expected_answer": "...",
                    "blooms_level": "Analyze",
                    "topic": "..."
                }}
            ]
        }}
    ]
}}

Generate the complete question paper now. Return ONLY valid JSON, no additional text."""
        )

        self.chat_prompt = PromptTemplate(
            input_variables=["context", "question", "chat_history"],
            template="""You are an intelligent academic assistant for college faculty. 
You help with syllabus-related queries, question paper preparation, and academic guidance.

SYLLABUS CONTEXT:
{context}

CHAT HISTORY:
{chat_history}

FACULTY QUESTION: {question}

Provide a helpful, detailed, and academically appropriate response. 
If the question is about generating questions, suggest appropriate question types, 
Bloom's taxonomy levels, and marking schemes.
If the context doesn't contain relevant information, say so honestly.

RESPONSE:"""
        )

    def generate_question_paper(
        self,
        context: str,
        subject: str = "Computer Science",
        semester: str = "IV",
        department: str = "Computer Science & Engineering",
        total_marks: int = 60,
        duration: str = "3 Hours",
        num_mcq: int = 10,
        num_short: int = 5,
        num_long: int = 3,
        blooms_levels: str = "Remember, Understand, Apply, Analyze",
        difficulty: str = "Medium",
        university_name: str = "University Examination",
        exam_type: str = "End Semester Examination",
    ) -> Dict:
        """
        Generate a complete question paper using Llama-3 with RAG context.
        """
        try:
            chain = LLMChain(llm=self.llm, prompt=self.question_paper_prompt)

            response = chain.invoke({
                "context": context,
                "subject": subject,
                "semester": semester,
                "department": department,
                "total_marks": total_marks,
                "duration": duration,
                "num_mcq": num_mcq,
                "num_short": num_short,
                "num_long": num_long,
                "blooms_levels": blooms_levels,
                "difficulty": difficulty,
                "university_name": university_name,
                "exam_type": exam_type,
            })

            # Parse JSON from response
            result_text = response["text"].strip()

            # Extract JSON from response (handle markdown code blocks)
            json_match = re.search(r'```(?:json)?\s*([\s\S]*?)\s*```', result_text)
            if json_match:
                result_text = json_match.group(1)

            paper = json.loads(result_text)

            return {
                "status": "success",
                "question_paper": paper,
            }

        except json.JSONDecodeError as e:
            return {
                "status": "partial_success",
                "question_paper": None,
                "raw_response": response["text"] if 'response' in dir() else "",
                "error": f"JSON parsing error: {str(e)}. The LLM response could not be parsed as JSON.",
            }
        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
            }

    def chat(
        self,
        question: str,
        context: str,
        chat_history: str = "",
    ) -> Dict:
        """
        Chat with the AI assistant about syllabus and question paper topics.
        """
        try:
            chain = LLMChain(llm=self.llm, prompt=self.chat_prompt)

            response = chain.invoke({
                "context": context,
                "question": question,
                "chat_history": chat_history,
            })

            return {
                "status": "success",
                "response": response["text"].strip(),
            }

        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
            }

    def get_blooms_info(self) -> Dict:
        """Return Bloom's Taxonomy level descriptions."""
        return self.BLOOMS_LEVELS
