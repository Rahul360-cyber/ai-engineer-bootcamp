from entity_linker import extract_query_entities, link_entity
from graph_retriever import retrieve_prequisites
import networkx as nx
from hybrid_retriever import advanced_hybrid_search
from google import genai
import os 

def graph_search(question : str , graph:nx.MultiDiGraph,entity_index:dict[str,str],entity_embeddings:dict,model,max_hops:int=2)-> list[dict]:
    
    query_retrieve = extract_query_entities(question)
    final_result = []
    for i in query_retrieve:
        L_e = link_entity(i,entity_index,entity_embeddings,model)
        if L_e is not None:
            prequisites = retrieve_prequisites(graph,L_e,max_hops=max_hops)  
        else:
            continue
        final_result.append({"entity":i,
                             "concept_id":L_e,
                             "prerequisites":prequisites})   


    return final_result

def hybrid_graph_search(question:str,
                         graph : nx.MultiDiGraph,
                         entity_index:dict[str,str],
                         entity_embeddings:dict,
                         model,
                         top_k:int = 5,
                         max_hops : int = 2)-> dict:
    adv_Search = advanced_hybrid_search(question,model,top_k=top_k)
    gr_search = graph_search(question,graph,entity_index,entity_embeddings,model,max_hops=max_hops)
    return {"question":question,
            "document_results":adv_Search,
            "graph_results": gr_search}
def build_graph_context(search_results:dict)->str:
    context_parts = []
    for item in search_results["document_results"]:
        if item is not None:
            documents = item["documents"]
            metadata = item["metadata"]
            context_parts.append("DOCUMENT EVIDENCE:\n"
            f"Source: {metadata['SOURCE']}\n"
            f"Page: {metadata['page']}\n"
            f"Content: {documents}"
                )
    for item1 in search_results["graph_results"]:
        if item1 is not None:
            entity = item1["entity"]
            concept_ids = item1["concept_id"]
            context_parts.append("KNOWLEDGE GRAPH:\n"
                f"concept :{entity} ({concept_ids})"
            )
            for i in item1["prerequisites"]:
                name = i["name"]
                distance = i["distance"]
                context_parts.append(f"prerequisites:{name}(distance:{distance}")
    return "\n\n".join(context_parts)
    
def generate_graph_answer(question:str,context:str) -> str:
    if context is "":
        return ("no generation of answer")

    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

    prompt = f"""
               Answer using the supplied context only.
               Use graph relationships to explain conceptual dependencies.
               Cite document sources when available.
               Avoid presenting unverified graph relationships as established facts.
               Abstain when insufficient evidence exists.
              question:
              {question}
              context:
              {context}              
              """  
    response = client.models.generate_content(model = os.environ["GEMINI_MODEL"],contents = prompt)
    if response.text is not None:
              return response.text
    else:
        return "couldnt generate answer"
