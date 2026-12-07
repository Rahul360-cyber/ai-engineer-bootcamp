from rank_bm25 import BM25Okapi
import re
from vector_store import collection,query_chunks
from reranker import rerank
from query_transform import rewrite_query,generate_multiple_queries,generate_hypothetical_document

data = collection.get(include = ["documents","metadatas"])

def build_bm25_index():
    data = collection.get(include = ["documents","metadatas"])

    documents = data["documents"]
    ids = data["ids"]
    metadatas = data["metadatas"]

    if not documents:
        raise ValueError("No documents in ChromaDB")

    tokenized_documents = [tokenize(document) for document in documents]

    bm25 = BM25Okapi(tokenized_documents)

    return bm25,ids,documents,metadatas

def sparse_search(question: str , top_k:int = 3):
    bm25,ids,documents,metadatas = build_bm25_index()

    tokenized_query = tokenize(question)
    scores = bm25.get_scores(tokenized_query)

    ranked_results = sorted(zip(ids,documents,metadatas,scores) , key = lambda item: item[3],reverse =  True)[:top_k]
    final_result = []
    for id,document,metadata,score in ranked_results:
        final_result.append( {"id": id,
                "documents" : document,

                 "metadata" :metadata,
                  "score" : score })

    return final_result

documents =["the model was a spectral compressor and vision transformer",
             "Random forest predicts vegetations heights",
             "The thesis uses Huber loss for neural network training",
             "version v22 uses Random forest for height prediction",]

tokenized_documents =[ document.lower().split() for document in documents]



bm25 = BM25Okapi(tokenized_documents)

query = "which model version uses Random forest?"
tokenized_query = query.lower().split()

scores = bm25.get_scores(tokenized_query)

ranked_results = sorted(zip(documents,scores),key = lambda item: item[1],reverse = True)

for document, score in ranked_results:
    print(f"{score:.3f} | {document}")


def tokenize(text:str) -> list[str]:
    return re.findall(r"\b\w+\b",text.lower())

def reciprocal_rank_fusion(sparse_results,dense_results,k: int = 60,top_k: int = 3):
    fused_scores = {}
    chunk_data = {}

    for rank,item in enumerate(sparse_results,start = 1):
        chunk_id = item["id"]

        fused_scores[chunk_id] = (fused_scores.get(chunk_id,0) + 1 /(k + rank))

        chunk_data[chunk_id] = item
    for rank,item in enumerate(dense_results,start = 1):
        chunk_id = item["id"]

        fused_scores[chunk_id] = (fused_scores.get(chunk_id,0) + 1 /(k + rank))
        chunk_data[chunk_id] = item 

    ranked_results = sorted(fused_scores.items(),key = lambda item: item[1],reverse = True)[:top_k]
    final_results = []
    for chunk_id , score in ranked_results:
        item = chunk_data[chunk_id]

        final_results.append({
            "id" : chunk_id,
            "documents" : item["documents"],
            "metadata" : item["metadata"],
            "rrf_score" : score        })

    return final_results

def hybrid_search(question:str,model,candidate_k : int = 20,top_k: int = 5):
    sparse_results = sparse_search(question , top_k = candidate_k)
    dense_results = query_chunks(question,model,top_k = candidate_k)
    rrf = reciprocal_rank_fusion(sparse_results,dense_results,k = 60,top_k = top_k)

    return rrf

def advanced_hybrid_search (question: str,model,candidate_k: int = 20 , fusion_k : int = 20 , top_k : int = 5) -> list[dict]:
    result_hyb = hybrid_search(question,model,candidate_k,fusion_k)
    final_rrf = rerank(question,result_hyb,top_k)

    return final_rrf

def multi_query_search(question:str,model,n_queries: int = 3,candidate_k : int = 20 ,fusion_k: int = 20 ,top_k : int = 5) -> list[dict]:
    queries = generate_multiple_queries(question,n_queries = n_queries)

    ranked_list =[]

    for query in queries:
        result = hybrid_search(query,model,candidate_k=candidate_k,top_k = fusion_k)
        ranked_list.append(results)

    fused_results = multi_rank_fusion(ranked_list,top_k=fusion_k)

    final_results = rerank(question,fused_results,top_k = top_k)

    return final_results

def multi_rank_fusion(ranked_lists : list[list[dict]], k : int = 60, top_k: int = 20) -> list[dict]:
    fused_scores = {}
    chunk_data = {}

    
    for results in ranked_lists:
        for rank,item in enumerate(results, start = 1):
            chunk_id = item["id"]
            fused_scores[chunk_id] = (
                fused_scores.get(chunk_id, 0)
                + 1 / (k + rank)
            )
            chunk_data[chunk_id] = item
    ranked_results = sorted(fused_scores.items(),key = lambda item: item[1],reverse = True)[:top_k]
    final_results = []
    for chunk_id , score in ranked_results:
        item = chunk_data[chunk_id]

        final_results.append({
            "id" : chunk_id,
            "documents" : item["documents"],
            "metadata" : item["metadata"],
            "mrf_score" : score        })

    return final_results

def hyde_search(
    question: str,
    model,
    candidate_k: int = 20,
    fusion_k: int = 20,
    top_k: int = 5
) -> list[dict]:

    hypothetical_doc = generate_hypothetical_document(question)

    dense_results = query_chunks(
        hypothetical_doc,
        model,
        top_k=candidate_k
    )

    sparse_results = sparse_search(
        question,
        top_k=candidate_k
    )

    fused_results = reciprocal_rank_fusion(
        sparse_results,
        dense_results,
        k=60,
        top_k=fusion_k
    )

    final_results = rerank(
        question,
        fused_results,
        top_k=top_k
    )

    return final_results



    

if __name__ == "__main__":
    from sentence_transformers import SentenceTransformer

    model = SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2"
    )

    results = advanced_hybrid_search(
        question="What architecture was used for height estimation?",
        model=model
    )

    for rank, item in enumerate(results, start=1):
        print(f"\nRank: {rank}")
        print(f"ID: {item['id']}")
        print(f"RRF score: {item['rrf_score']}")
        print(f"Rerank score: {item['rerank_score']}")
        print(f"Metadata: {item['metadata']}")
        print(f"Document: {item['documents']}")


