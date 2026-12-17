from graph_search import build_graph_context

def test_combined_graph_context():
    search_results = {
        "document_results": [
            {
                "documents": "The power rule differentiates powers of x.",
                "metadata": {
                    "SOURCE": "calculus.pdf",
                    "page": 3
                }
            }
        ],
        "graph_results": [
            {
                "entity": "Power rule",
                "concept_id": "power_rule",
                "prerequisites": [
                    {
                        "name": "Law of indices",
                        "distance": 1
                    }
                ]
            }
        ]
    }

    context = build_graph_context(search_results)

    assert "calculus.pdf" in context
    assert "power rule" in context.lower()
    assert "Law of indices" in context
    assert "DOCUMENT EVIDENCE" in context
    assert "KNOWLEDGE GRAPH" in context