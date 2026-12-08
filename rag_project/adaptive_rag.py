from google import genai
from typing import Literal
import os

from hybrid_retriever import (advanced_hybrid_search,multi_query_search,hyde_search)

Route = Literal["direct","hybrid","multi_query","hyde"]

def classify_query(question: str) -> Route:

    client = genai.Client(
        api_key=os.environ["GEMINI_API_KEY"]
    )

    prompt = f"""
    Classify the user question into exactly one category.

    direct:
    Greetings or general conversational questions that
    do not require information from indexed documents.

    hybrid:
    Standard questions about indexed documents,
    including exact technical terms and identifiers.
    Use this category when uncertain.

    multi_query:
    Complex questions involving comparisons,
    multiple concepts or several information needs.

    hyde:
    Conceptual questions where richer semantic
    representations may improve document retrieval.

    Never choose direct for questions requiring
    information from indexed documents.

    Return only one label:
    direct, hybrid, multi_query, hyde.

    Question:
    {question}
    """

    response = client.models.generate_content(
        model="gemini-3.6-flash",
        contents=prompt
    )

    route = (response.text or "").strip().lower()

    if route in ("direct", "hybrid", "multi_query", "hyde"):
        return route

    return "hybrid"



    

def adaptive_search(question:str,model,top_k:int = 5)-> dict:
    route = classify_query(question)
    final_result = {}
    if route == "direct":
        return {"route":route,"results":[]}
    elif route == "hybrid":
        result = advanced_hybrid_search(question,model,top_k=top_k)
        final_result.update({"route":route,
                            "results":result})
        return final_result
    elif route == "multi_query":
        result = multi_query_search(question,model,top_k=top_k)
        final_result.update({"route":route,
                            "results":result})
        return final_result
    elif route == "hyde":
        result = hyde_search(question,model,top_k=top_k)
        final_result.update({"route":route,
                            "results":result})
        return final_result
    else:
        route = "hybrid"
        result =   advanced_hybrid_search(question,model,top_k=top_k)

    return{"route":route,
           "results":result}
