import networkx as nx

graph = nx.MultiDiGraph()
'''
graph.add_node("power_rule",
               name = "power_rule",
               kind = "core")

graph.add_node("law_of indices",
               name = "law of indices",
               kind = "foundation")

graph.add_node("polynomial",
               name = "differentiating polynomials",
               kind = "core")

graph.add_edge("law_of_indices",
               "power_rule",
               key = "prerequisite",
               strength = 1.0)

graph.add_edge("power_rule",
               "polynomial",
               key = "prerequisite",
               strength = 1.0)
'''

concepts =  [   {"id" : "indices",
                 "name" : "Law of indices",
                 "kind"  : "foundation"},
                 {"id" : "power_rule",
                  "name" : "Power rule",
                  "kind" : "core"},
                  {"id" : "polynomial",
                   "name" : "Differentiating polynomials",
                   "kind" : "core"}]

relationships = [{
                        "from_id" : "indices",
                        "to_id" : "power_rule",
                        "type" : "prerequisite",
                        "strength" : 1.0
                  },
                  {
                          "from_id" : "power_rule",
                          "to_id" : "polynomial",
                          "type" : "prerequisite",
                          "strength" : 1.0
                 }]


def build_knowledge_graph(concepts:list[dict],relationships:list[dict]) -> nx.MultiDiGraph:
     graph = nx.MultiDiGraph()
     for concept in concepts:
          graph.add_node(concept["id"],
                         name = concept["name"],
                         kind= concept["kind"])

     for relationship in relationships:
         from_id = relationship["from_id"]
         to_id = relationship["to_id"]
         if from_id not in graph or to_id not in graph:
               raise ValueError("Invalid edge endpoint")
         graph.add_edge(from_id,
                    to_id,
                    key = relationship["type"],
                    type = relationship["type"],
                    strength = relationship["strength"])
     
     return graph

graph = build_knowledge_graph(
    concepts,
    relationships
)




def get_prequisite_graph(graph : nx.MultiDiGraph) -> nx.DiGraph:

     prequisite_graph = nx.DiGraph()

     prequisite_graph.add_nodes_from(graph.nodes(data=True))

     for from_id , to_id, key, data in graph.edges(keys = True,data = True):
          if key == "prequisite":
               prequisite_graph.add_edge(from_id,to_id,**data)

     return prequisite_graph

def validate_prequisites(graph : nx.MultiDiGraph) -> bool:
     pre_graph = get_prequisite_graph(graph)
     if not nx.is_directed_acyclic_graph(pre_graph):
          cycle = nx.find_cycle(pre_graph)
          raise ValueError(f"contains cycle : {cycle}")
     
     return True



graph.add_edge("polynomial","indices",
               key = "prequisite",
               type = "prequisite",
               strength = 1.0)
graph.remove_edge(
    "polynomial",
    "indices",
    key="prequisite"
)





def retrieve_prequisites(graph:nx.MultiDiGraph,concept_id:str , max_hops: int = 2)-> list[dict]:
     if max_hops < 0:
        raise ValueError("max_hops cannot be negative")
     pre_graph = get_prequisite_graph(graph)
     final_retrieval =[]
     if concept_id not in pre_graph:
          raise ValueError(f"Unknown concept : {concept_id}")
     
     resersed_graph = pre_graph.reverse(copy=False)

     distances = nx.single_source_shortest_path_length(resersed_graph,source  = concept_id, cutoff = max_hops)

     for node_id,distance in distances.items():
          if distance == 0:
               continue
          final_retrieval.append({
               "id" : node_id,
               "name" : graph.nodes[node_id]["name"],
               "kind" : graph.nodes[node_id]["kind"],
               "distance" : distance        
                })
     return sorted(
        final_retrieval,
        key=lambda item: (item["distance"], item["id"])
              )
if __name__ == "__main__":

    graph = build_knowledge_graph(concepts, relationships)

    print(list(graph.nodes(data=True)))
    print(list(graph.edges(keys=True, data=True)))

    print(validate_prequisites(graph))

    print(retrieve_prequisites(graph, "polynomial", 2))
    print(retrieve_prequisites(graph, "polynomial", 1))
    print(retrieve_prequisites(graph, "polynomial", 0))