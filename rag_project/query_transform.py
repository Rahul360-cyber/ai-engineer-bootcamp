from google import genai
import os 
from vector_store import query_chunks
def rewrite_query(question:str) -> str:
    client = genai.Client(api_key = os.environ["GEMINI_API_KEY"])

    Prompt = f"""rewrite the question for document retrrieval. 
                 preserve the original meaning and intent. 
                 include keyterms supported by the question.
                 never answer the question or invent information. 
                 return only the rewritten query.
          Question:
          {question}
               """
    response = client.models.generate_content(model = "gemini-3.6-flash",contents = Prompt)

    if not response.text:
        return question 
    else: 
        return response.text.strip()

def generate_multiple_queries(question:str,n_queries: int = 3) -> list[str]:
    client = genai.Client(api_key = os.environ["GEMINI_API_KEY"])

    prompt = f"""generate {n_queries} based on the question,one per line,without numbering or explanations.
                 preserve the original meaning and content.
                 include keyterms supported by the question.
                 never answer the question or invent information.
                 return only the three rewritten alternative search queries
            Question:
            {question}
                 """
    response = client.models.generate_content(model = "gemini-3.6-flash",contents = prompt) 
    queries = [line.strip() for line in (response.text or "").splitlines()
               if line.strip()]
    queries = list(dict.fromkeys([question] + queries))
    return queries[:n_queries + 1]

def generate_hypothetical_document(question:str) -> str:
    client = genai.Client(api_key = os.environ["GEMINI_API_KEY"])

    prompt = f"""
    Generate a short hypothetical document passage
    that could answer the following question.

    Write in an informative, technical style.
    Focus on relevant concepts and terminology.
    Avoid inventing specific numerical results,
    citations or named sources.

    Return only the hypothetical passage.

    Question:
    {question}
    """
    response = client.models.generate_content(model = "gemini-3.6-flash",contents = prompt)
    if response:
        return question
    else:
        response.text.strip()

hypothetical_document = generate_hypothetical_document(question)

candidates = query_chunks(hypothetical_document,model,top_k = 20)