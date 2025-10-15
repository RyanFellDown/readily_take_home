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
modelAnalysis = GenerativeModel("publishers/google/models/gemini-2.5-flash-lite")


#   This function takes in the list of numbered questions, analyzes them, and then compares that to the condensed
#   or summarized policy data. If it's true, it states this along with the evidence pointing to that. If false,
#   it simply returns false.
def answerQuestion():
    policies_condensed_path = "../data/Cleaned Files/policies_summarized.json"
    questions = json.load(open('../data/Cleaned Files/extracted_questions.json'))

    with open(policies_condensed_path, 'r') as f:
        data = json.load(f)
    answers = []
    """
    batch_size = 5
    for i in range(0, len(questions), batch_size):
        #If we're over the end of the questions list, then just grab the last few.
        if i+batch_size >= len(questions):
            subset = questions[i:len(questions)-1]
        else:
            subset = questions[i:i + batch_size]
        prompt = f
            You are a compliance auditor reviewing policy documents.
            Each question asks whether there is a policy that supports it.
            
            Instructions:
            1. Read the questions carefully.
            2. Determine if the question is explicitly or implicitly answered by a policy, searching for answers in places like the web.
            3. Respond with:
               - "supported" if the policy clearly addresses it.
               - "contradicted" if the policy conflicts with it.
               - "not_mentioned" if it is not addressed at all.
            4. If supported, quote the relevant part of the policy.
            5. If not supported, then just return 'N/A'.
            
            Question:
            "{q}"
            
            Respond **only** with valid JSON (no markdown, no code blocks, no backticks).  
            Format exactly as:
            
            "question_number": {i},
            "status": "supported / contradicted / not_mentioned",
            "explanation": "..."
            
        

        try:
            #Call the model with the prompt, then strip the text.
            response = modelAnalysis.generate_content(prompt)
            response_text = response.text.strip("\n")
            response_text = re.sub(r"```(?:json)?", "", response_text)
            response_text = response_text.strip("` \n")

            answers.append(response_text)

        except Exception as e:
            #If the prompt doesn't work, then return an error.
            answers.append({
                "question": q,
                "status": "error",
                "explanation": str(e)
            })
        print(answers[i-1])
        i+=1
        #if i == 1:
            #break
    """

    #Run through each of the questions, entering the prompt and returning all the answers.
    prompt = f"""
            You are a compliance auditor reviewing policy documents.
            Each question asks whether there is a policy that supports it.
            Make sure to return {len(questions)} questions, one answer for each question.
            
            Instructions:
            1. Read the questions carefully from each index in the list provided. Determine the length of the list and respond with that many answers.
            2. Determine if each question is explicitly or implicitly answered by a policy, searching for answers in places like the web.
            3. For each question in the list, respond with:
               - "supported" if the policy clearly addresses it.
               - "contradicted" if the policy conflicts with it.
               - "not_mentioned" if it is not addressed at all.
            4. If supported, quote the relevant part of the policy in the explanation.
            5. If not supported, then just return 'N/A' in the explanation.
            
            
            Respond **only** with valid JSON (no markdown, no code blocks, no backticks).  
            Format each answer, whether supported, contradicted, or not mentioned, for each question from the list exactly as:
            
            "question_number": "...",
            "status": "supported / contradicted / not_mentioned",
            "explanation": "..."
            
            Make sure that question_number starts with one and increments from there.
            
            Questions: {questions}
        """

    try:
        #Call the model with the prompt, then strip the text.
        response = modelAnalysis.generate_content(prompt)
        response_text = response.text.strip("\n")
        response_text = re.sub(r"```(?:json)?", "", response_text)
        response_text = response_text.strip("` \n")
        print(response_text)

        answers.append(response_text)

    except Exception as e:
         #If the prompt doesn't work, then return an error.
        answers.append({
            "question": 0,
            "status": "error",
            "explanation": str(e)
        })
    print(answers)


    with open("../data/Cleaned Files/final_answers.json", "w") as outfile:
        json.dump(answers, outfile)