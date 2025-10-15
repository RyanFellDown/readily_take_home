from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import subprocess
import tempfile
import uvicorn
import json
import sys
import os
import asyncio

asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from PDF_processing import pdf_read_in
from PDF_processing import pdf_answer_questions

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # or ["http://localhost:5173"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

results = {}

@app.post("/policyAnalysis")
async def policyAnalysis(file: UploadFile = File(...)):
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
        tmp_path = tmp_file.name
        tmp_file.write(await file.read())

    print("receieved the file!")

    try:
        print("attempting to read in the pdf...")
        pdf_read_in.findQuestionsPDF(tmp_path)

        print("done reading the file! answering questions...")
        pdf_answer_questions.answerQuestion()

        with open("../data/Cleaned Files/final_answers.json", "r") as file:
            policyAnswers = json.load(file)

        parsed = [json.loads(item) for item in policyAnswers]

        print("got the answers!")

        return parsed

    except subprocess.CalledProcessError as e:
        return JSONResponse(
            content={"error": "analyze_policy.py failed", "details": str(e)},
            status_code=500
        )

    finally:
        os.remove(tmp_path)



if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)