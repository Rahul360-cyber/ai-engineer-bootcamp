import re 
import networkx as nx 
from graph_extractor import generate_graph_from_text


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
     
     
     

