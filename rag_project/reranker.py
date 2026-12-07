from sentence_transformers import CrossEncoder
from functools import lru_cache

@lru_cache(maxsize =  1)
def get_reranker():
    return CrossEncoder("cross-encoder/ms-macro-MiniLM-L6-v2")

def rerank(question : str ,candidates: list[dict],top_k : int = 5) -> list[dict]:
    if not candidates :
        return []

    model = get_reranker()
    pairs = [(question,item['documents']) for item in candidates ]
    scores = model.predict(pairs)

    ranked_obs = sorted(zip(candidates,scores),key = lambda item :item[1],reverse =  True ) [:top_k]
    final_results = []
    for i,j in ranked_obs:
        final_results.append({
            "id" : i["id"],
            "documents" : i["documents"],
            "metadata" : i["metadata"],
            "rerank_score" : float(j)
        })

    return final_results
