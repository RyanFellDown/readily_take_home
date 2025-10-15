from collections import Counter
from google import genai
import pandas as pd
import fitz
from vertexai.preview.generative_models import GenerativeModel
import vertexai
import json
import re
import os

#These lines all load in the environment, the project, and which models to use.
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = r"C:\Users\ryanf\Documents\Readily_Project_Ryan_Fell\data\Cleaned Files\lucid-office-475121-v0-e7d6eec25a29.json"

vertexai.init(
    project="lucid-office-475121-v0",
    location="us-central1"
)

#PDF analysis should use the image version of Gemini for best recognition and speed; the analysis part will use flash-lite for equal speed and analysis accuracy.
model = GenerativeModel("publishers/google/models/gemini-2.5-flash-image")


#1. Looking into all of the policies, combining them into one large piece of text for the script to use.
#   It will skip if we've already done this.
def extractAllPolicies():
    path = '../data/Policies'
    fileList = os.listdir(path)
    allPolicies = ""
    Path2 = []
    for x in fileList:
        Path2.append(path + '/' + x)

    for i in Path2:
        filelist2 = os.listdir(i)
        for policy in filelist2:
            policyFilePath = i + '/' + policy
            print(policyFilePath)
            if policyFilePath.endswith('.pdf'):
                with fitz.open(policyFilePath) as doc:
                    for page in doc:
                        allPolicies += page.get_text()

    print(len(allPolicies))
    return allPolicies


def local_summarize(text, max_sentences):
    # Split text into "sentences" using punctuation marks
    sentences = re.split(r'(?<=[.!?])\s+', text)

    if len(sentences) <= max_sentences:
        return " ".join(sentences)

    # Simple scoring: count the number of words in each sentence
    # (you can also score based on keyword frequency)
    scored_sentences = [(len(s.split()), s) for s in sentences]

    # Sort by length (or you could use other heuristics)
    scored_sentences.sort(reverse=True)  # longest first

    # Pick top N sentences
    top_sentences = [s for _, s in scored_sentences[:max_sentences]]

    # Return as a single string
    summarized = " ".join(top_sentences)
    print(len(summarized))
    return summarized


#2. Analyze all policies and summarize them for constant usage later (aka, doesn't need to occur more than one time globally).
def analyzePolicies(allPolicies: str):
    prompt = f"""
            You are an expert policy analyst. Summarize the text below in JSON:
            [ "title": null, "summary": "<3 paragraphs>", "key_points": ["..."], "citations": [] ]
            Output ONLY valid JSON. If field is not present, set null or empty list.
            Text: {allPolicies}
    """

    # Call the model with the prompt, then strip the text.
    response = model.generate_content(prompt)


    with open("../data/Cleaned Files/policies_summarized.json", "w") as outfile:
        json.dump(response.text, outfile)

    return response.text


text = extractAllPolicies()
summarized = local_summarize(text, 400)
analyzePolicies(summarized)