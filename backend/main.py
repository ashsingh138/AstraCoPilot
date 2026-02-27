from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
import shutil
import os

from document_loader import load_and_split
from rag import create_vectorstore, get_answer
from math_agent import execute_math

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "../data/papers"

os.makedirs(UPLOAD_DIR, exist_ok=True)

@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):

    path = f"{UPLOAD_DIR}/{file.filename}"

    with open(path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    chunks = load_and_split(path)

    create_vectorstore(chunks)

    return {"message": "Document processed successfully"}

@app.post("/ask")
async def ask_question(query: str):

    response = get_answer(query)

    return response

@app.post("/math")
async def math_execution(code: str):

    result = execute_math(code)

    return {"result": result}