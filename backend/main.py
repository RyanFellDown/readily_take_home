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
        """
        print("attempting to read in the pdf...")
        doc_data = pdf_read_in.normalizePDFText(tmp_path)
        pdf_read_in.returnNumberedQuestions(doc_data)


        print("done reading the file! answering questions...")
        pdf_answer_questions.answerQuestion()

        with open("../data/Cleaned Files/final_answers.json", "r") as file:
            policyAnswers = json.load(file)

        parsed = [json.loads(item) for item in policyAnswers]

        print("got the answers!")
        """
        print("attempting to read in the pdf...")
        doc_data = pdf_read_in.normalizePDFText(tmp_path)
        pdf_read_in.returnNumberedQuestions(doc_data)

        retrieval_results = pdf_answer_questions.embedQuestions()

        answers = pdf_answer_questions.answer_all_questions_parallel(retrieval_results, max_workers=8)

        print(answers)

        with open("../data/Cleaned Files/final_answers.json", "w") as outfile:
            json.dump(answers, outfile)

        # Convert string → Python list
        newAnswer = []
        for answer in answers:
            newAnswer.append(answer.replace("```json", "").replace("```", "").strip())

        newAnswer.sort(key=lambda q: int(q["question_number"]))

        print("got the answers!")


        return newAnswer

    except subprocess.CalledProcessError as e:
        return JSONResponse(
            content={"error": "analyze_policy.py failed", "details": str(e)},
            status_code=500
        )

    finally:
        os.remove(tmp_path)



if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)