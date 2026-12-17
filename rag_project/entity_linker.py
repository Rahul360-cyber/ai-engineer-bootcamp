import re 
import networkx as nx 
from graph_extractor import generate_graph_from_text
import numpy as np
from pydantic import BaseModel
import os
from google import genai
class QueryEntitles(BaseModel):
     entities : list[str]


def normalize_entity(text: str) -> str:

    text = text.lower().strip()

    text = re.sub(r"[_-]+", " ", text)

    text = re.sub(r"\s+", " ", text)

    return text.strip()



def build_entity_index(graph: nx.MultiDiGraph) -> dict[str,str]:
    entity_pair ={}
    data = graph.nodes(data=True)
    for i,attributes in data:
        name = normalize_entity(attributes["name"])
        if name not in entity_pair:
               entity_pair[name] = i
        else:
             raise ValueError("duplictate ids are present")
    return entity_pair

    
def exact_entity_link(entity_name :str,entity_index : dict[str,str]) -> str | None:
     n_e = normalize_entity(entity_name)
     if entity_index.get(n_e):
          return entity_index[n_e]
     else:
          return None



def build_entity_embeddings(graph:nx.MultiDiGraph,model)-> dict:
     data = graph.nodes(data = True)
     ids = []
     names = []
     for node_id,attributes in data :
           ids.append(node_id)
           names.append(attributes["name"])
     embeddings = model.encode(names)
     return {"id":ids,
             "names":names,
             "embeddings" :embeddings}


def semantity_entity_link(entity_name:str,entity_embeddings:dict,model,threshold:float = 0.65)-> str | None:
     entity_embed = model.encode(entity_name)
     stored_embed = entity_embeddings["embeddings"]
     scores =[]
     for embedding in stored_embed:
        similarity = np.dot(entity_embed,embedding) / (np.linalg.norm(entity_embed) * np.linalg.norm(embedding))
        scores.append(similarity)   
     best_index = np.argmax(scores)
     best_score = scores[best_index]
     if best_score > threshold:
          return entity_embeddings["ids"][best_index]
     else:
         return  None
def link_entity(entity_name:str,
                entity_index: dict[str,str],
                entity_embeddings: dict,
                model,
                threshold: float = 0.65) -> str | None:
    e_e_l = exact_entity_link(entity_name,entity_index)
    if e_e_l is not None:
         return e_e_l
    else:
         s_e_l =  semantity_entity_link(entity_name,entity_embeddings,model,threshold)
         if s_e_l is not None:
              return s_e_l
         else:
              return None
    
         
     

def extract_query_entities(question:str)-> list[str]:
     client = genai.Client(api_key = os.environ["GEMINI_API_KEY"])

     prompt = f"""
               Extract domain-specific concepts explicitly mentioned or clearly referenced question.
               Preserve their original meaning.
               Never answer the question.
               Never invent unrelated concepts.
               Return an empty list when no relevamt entities exist.
               question:
               {question}
              """
     response = client.models.generate_content(model = os.environ["GEMINI_MODEL"],contents = prompt,config = {"response_mime_type":"application/json","response_schema":QueryEntitles})

     if not response.text:
          raise ValueError("Empty extraction response")

     result = QueryEntitles.model_validate_json(response.text)

     return result.entities