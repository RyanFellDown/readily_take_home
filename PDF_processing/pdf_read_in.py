from google.genai import types
from google import genai
import json
import re

#load_dotenv()
#gemini_key = os.getenv('AIzaSyCFfURu_2FzD_KHOZk0LgZOBZBq4JU_wM8')
client = genai.Client(api_key='AIzaSyCFfURu_2FzD_KHOZk0LgZOBZBq4JU_wM8')

#print(gemini_key)
path = '../data\Audit Questions.pdf'


#   This pulls the questions from the PDF file and then formats them into an ordered list of items.
def findQuestionsPDF(path):
    with open(path, "rb") as f:
        doc_data = f.read()

    prompt = f"Extract and list all questions from this document. Number them clearly."

    response = client.models.generate_content(
        model="gemini-2.5-flash-lite",
        contents=[
            types.Part.from_bytes(
                data=doc_data,
                mime_type='application/pdf',
            ),
            prompt,
        ],
    )

    print(response.text)
    summary_analysis = response.text

    questions = re.findall(r'\d+\.\s+(.*?)(?=\n\d+\.|\Z)', summary_analysis, re.S)
    print(f"Extracted {len(questions)} questions.")
    print(questions, len(questions))  # See the first few

    with open('../data/Cleaned Files/extracted_questions.json', 'w') as f:
        json.dump(questions, f)

    return questions