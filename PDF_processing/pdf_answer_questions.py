from vertexai.preview.generative_models import GenerativeModel
from vertexai.preview.language_models import TextEmbeddingModel
from concurrent.futures import ThreadPoolExecutor, as_completed
import numpy as np
import vertexai
import pickle
import faiss
import json
import re
import os

#These lines all load in the environment, the project, and which models to use.
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = r"C:\Users\ryanf\AppData\Roaming\gcloud\application_default_credentials.json"

vertexai.init(
    project="lucid-office-475121-v0",
    location="us-central1"
)

#PDF analysis should use the image version of Gemini for best recognition and speed; the analysis part will use flash-lite for equal speed and analysis accuracy.
embeddedModel = TextEmbeddingModel.from_pretrained("publishers/google/models/gemini-embedding-001")
modelAnalysis = GenerativeModel("publishers/google/models/gemini-2.5-flash")

#   This function takes in the list of numbered questions, analyzes them, and then compares that to the condensed
#   or summarized policy data. If it's true, it states this along with the evidence pointing to that. If false,
#   it simply returns false.

def embedQuestions():
    top_k = 4
    np.random.seed(42)
    faiss.omp_set_num_threads(1)

    index = faiss.read_index("../data/Cleaned Files/embeddings.index")
    with open("../data/Cleaned Files/chunks.pkl", "rb") as f:
        chunks = pickle.load(f)

    with open("../data/Cleaned Files/extracted_questions.json", "r", encoding="utf-8") as f:
        questions = json.load(f)

    # Batch embed all questions at once
    embeddings = embeddedModel.get_embeddings(questions)
    q_vectors = np.array([e.values for e in embeddings], dtype="float32")
    faiss.normalize_L2(q_vectors)

    # Retrieve top chunks for each question
    D, I = index.search(q_vectors, top_k)

    retrieval_results = []
    for q, indices in zip(questions, I):
        context = "\n\n".join(chunks[i] for i in indices)
        retrieval_results.append({"question": q, "context": context})


    return retrieval_results


def answerQuestion(retrieval_results, question, context):
    # Build a prompt for the LLM
    prompt = f"""
                You are a compliance auditor reviewing policy documents.
                Each question asks whether there is a policy that supports it.
                Make sure to return {len(retrieval_results)} questions, one answer for each question.

                Instructions:
                1. Read the questions carefully from each index in the list provided. Determine the length of the list and respond with that many answers.
                2. Determine if each question is explicitly or implicitly answered by a policy, searching for answers ONLY from the provided context.
                3. For each question in the list, respond with:
                    - "supported" if the policy clearly addresses it (explicitly or implicitly).
                    - "contradicted" if the policy conflicts with it.
                    - "not_mentioned" if it is not addressed at all.
                4. If supported, quote the relevant part of the policy in the explanation. Limit it to 4 sentences maximum.
                5. If not supported, then just return 'N/A' in the explanation.


                Respond **only** with valid JSON (no markdown, no code blocks, no backticks).  
                Format each answer, whether supported, contradicted, or not mentioned, for each question from the list exactly as:

                "question_number": "...",
                "status": "supported / contradicted / not_mentioned",
                "explanation": "..."

                Question:
                {question}

                Context:
                {context}
                """

    # Generate a response with low randomness with temperature set to 0.
    try:
        response = modelAnalysis.generate_content(prompt, generation_config={"temperature": 0}).text.strip()
        return response
    except Exception as e:
        return {"question": question, "error": str(e)}




    # Build a prompt for the LLM
    prompt = f"""
        You are a compliance auditor reviewing policy documents.
        Each question asks whether there is a policy that supports it.
        Make sure to return {len(retrieval_results)} questions, one answer for each question.
            
        Instructions:
        1. Read the questions carefully from each index in the list provided. Determine the length of the list and respond with that many answers.
        2. Determine if each question is explicitly or implicitly answered by a policy, searching for answers ONLY from the provided context.
        3. For each question in the list, respond with:
            - "supported" if the policy clearly addresses it (explicitly or implicitly).
            - "contradicted" if the policy conflicts with it.
            - "not_mentioned" if it is not addressed at all.
        4. If supported, quote the relevant part of the policy in the explanation.
        5. If not supported, then just return 'N/A' in the explanation.
            
            
        Respond **only** with valid JSON (no markdown, no code blocks, no backticks).  
        Format each answer, whether supported, contradicted, or not mentioned, for each question from the list exactly as:
            
        "question_number": "...",
        "status": "supported / contradicted / not_mentioned",
        "explanation": "..."
        
        Questions and provided context are:
        
        """

    i = 0
    for pair in retrieval_results:
        prompt += f"Question {i + 1}: {pair['question']}\nContext:\n{pair['context']}\n\n"
        i+=1

    # Generate answer
    return modelAnalysis.generate_content(prompt).text.strip()


    questions = json.load(open('../data/Cleaned Files/extracted_questions.json'))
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


def answer_all_questions_parallel(retrieval_results, max_workers=8):
    results = []
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_question = {
            executor.submit(
                answerQuestion,
                retrieval_results,
                r["question"],
                r["context"]
            ): r for r in retrieval_results
        }

        for future in as_completed(future_to_question):
            result = future.result()
            results.append(result)

    return results