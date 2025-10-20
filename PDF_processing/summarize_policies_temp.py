from vertexai.preview.language_models import TextEmbeddingModel
import numpy as np
import vertexai
import pickle
import faiss
import fitz
import time
import os

#These lines all load in the environment, the project, and which models to use.
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = r"C:\Users\ryanf\AppData\Roaming\gcloud\application_default_credentials.json"

vertexai.init(
    project="lucid-office-475121-v0",
    location="us-central1"
)

#PDF analysis should use the image version of Gemini for best recognition and speed; the analysis part will use flash-lite for equal speed and analysis accuracy.
model = TextEmbeddingModel.from_pretrained("publishers/google/models/gemini-embedding-001")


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

def createChunks(allPolicies, max_tokens, overlap_tokens):
    words = allPolicies.split()
    chunks = []
    start = 0
    while start < len(words):
        end = min(start + max_tokens, len(words))
        chunk = " ".join(words[start:end])
        chunks.append(chunk)

        # move start forward but overlap. Makes it so we keep
        # the context from part of the previous chunk.
        start += (max_tokens - overlap_tokens)

    #print(chunks, len(chunks))

    return chunks


def createEmbeddings(chunks):
    # Dump all of the chunks into a file for later usage, when analyzing
    # the questions against the supplemental material.
    with open("../data/Cleaned Files/chunks.pkl", "wb") as f:
        pickle.dump(chunks, f)

    # Embed the chunks, convert to a list of floats
    all_vectors = []
    batch_size = 250
    delay = 60

    for i in range(0, len(chunks), batch_size):
        print("Starting!")
        batch = chunks[i:i + batch_size]
        embeddings = model.get_embeddings(batch)
        all_vectors.extend([e.values for e in embeddings])
        print(f"Processed batch {i // batch_size + 1}/{(len(chunks) // batch_size) + 1}")
        time.sleep(delay)

    print(len(all_vectors), "embeddings created with dimension", len(all_vectors[0]))
    return all_vectors


def faissStorage(all_vectors):
    arr = np.array(all_vectors, dtype="float32")
    faiss.normalize_L2(arr)
    index = faiss.IndexFlatIP(arr.shape[1])
    index.add(arr)
    faiss.write_index(index, "../data/Cleaned Files/embeddings.index")
    return index

allPolicies = extractAllPolicies()
chunks = createChunks(allPolicies, 1000, 50)
embeddings = createEmbeddings(chunks)
faissStorage(embeddings)