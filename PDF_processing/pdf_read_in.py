import pypdf
import json
import re


path = '../data\Audit Questions.pdf'


#   This pulls the questions from the PDF file and then formats them into an ordered list of items.
def normalizePDFText(path):
    doc_data = pypdf.PdfReader('../data\Audit Questions.pdf')
    pdfText = ""
    for page in doc_data.pages:
        pdfText += page.extract_text()

    print(pdfText, type(pdfText))

    """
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
    """

    # Fix cases like "3', '5." → "35."
    newText = re.sub(r"(\d)'\s*,\s*'(\d)", r"\1\2", pdfText)

    # Fix cases like "55.\n Does" → "55. Does"
    newText = re.sub(r"(\d+\.)\s*\n\s*", r"\1 ", newText)

    # Normalize the text so any part with "#\n." turns into "#."
    newText = re.sub(r'(?m)^(\d+)\s*\n\s*([.)])', r'\1\2', newText)

    print(pdfText == newText)

    return newText


def returnNumberedQuestions(doc_data):
    # This regex finds positions where a line starts with a numbering token like "1.", "1)", "1.1.", "a)"
    # It uses lookahead so split keeps the numbering at the start of each chunk.
    pattern = r'(?m)(?=(?:^\s*(?:\d+(?:\.\d+)*[\.\)]|[A-Za-z]\))) )'

    # This strips the text into a question per index of the a list.
    parts = [p.strip() for p in re.split(pattern, doc_data) if p.strip()]

    # If the doc has a top heading before the first numbered item, parts[0] might be that header
    # Detect and drop leading non-numbered text:
    if parts and not re.match(r'^\s*(?:\d+(?:\.\d+)*[\.\)]|[A-Za-z]\))', parts[0]):
        parts = parts[1:]

    print(parts, len(parts))

    with open("../data/Cleaned Files/extracted_questions.json", "w", encoding="utf-8") as f:
        json.dump(parts, f, ensure_ascii=False, indent=2)

    return parts

    """
    questions = re.findall(r'\d+\.\s+(.*?)(?=\n\d+\.|\Z)', summary_analysis, re.S)
    print(f"Extracted {len(questions)} questions.")
    print(questions, len(questions))  # See the first few

    with open('../data/Cleaned Files/extracted_questions.json', 'w') as f:
        json.dump(questions, f)

    return questions
    """