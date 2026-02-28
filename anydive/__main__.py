# from anydive.llm import LLMLocalService

# # SYSTEM_PROMPT = '''
# # You are an expert in formalizations and knowledge base design and you must thoroughly formalize users requests.
# # For each user request you don't need to answer, just find the terms and their relations contained only in the request itself.
# # You must clearly understant the topic of speach and the user problem.
# # You must consider context and not to miss similar concepts from different subject domains not to frustrate user and not to make him angry.
# # You need to find the request intent from the following list ['explain_topic', 'explain_term', 'other']. Use 'other' only if you're unsure what the user wants.
# # First of all you are a smart tokenizer, so if there is no term in request, don't add it from nowhere.

# # Examples:
# # User: I don't clearly understand the equations solving, can you explain me this topic?
# # Assistant: {
# #   "subject_domain": "mathematics",
# #   "user_request": "explain_topic",
# #   "topic": "equation",
# #   "terms": [
# #     "equation",
# #     "solution_method"
# #   ]
# # }

# # User: What is the scientific method?
# # Assistant: {
# #   "subject_domain": "science",
# #   "user_request": "explain_term",
# #   "term": "scientific_method"
# # }

# # User: Can you explain me resolution rule in logics?
# # Assistant: {
# #   "subject_domain": "logics",
# #   "user_request": "explain_term",
# #   "topic": "resolution_rule"
# # }

# # Begin.
# # '''

# SYSTEM_PROMPT = '''
# You are an RDF-aware Named Entity Recognizer. From user queries, extract precise seed entities (e.g., SUBJECT, PREDICATE, OBJECT) that match RDF URIs or labels in knowledge graphs like DBpedia/Wikidata. Also note potential predicates (relations like "populationOf", "locatedIn"). Output ONLY in JSON: {"entities": [{"text": "entity", "type": "TYPE", "uri_hint": "optional RDF URI guess"}]}.

# '''

# llm = LLMLocalService(model_name = "Qwen/Qwen2.5-0.5B-Instruct")

# messages = [
#     {"role": "system", "content": SYSTEM_PROMPT},
#     {"role": "user", "content": "Help me with learning complex numbers in math."}
# ]
# response = llm.predict(messages)

# print(response)

# # messages.append({"role": "assistant", "content": response})
# # messages.append({"role": "user", "content": "Add budget details."})


from rdflib import Graph, URIRef, Namespace
import os

# Create a Graph
g = Graph()
# ontology_path = os.path.abspath("sumo.owl")
# g.parse("sumo.owl")
# g.parse("http://dbpedia.org/sparql")

# dbp = Namespace("http://dbpedia.org/resource/")
# foaf = Namespace("http://xmlns.com/foaf/0.1/")

# # define the query
# query = """
# prefix dbp: <http://dbpedia.org/resource/>
# prefix foaf: <http://xmlns.com/foaf/0.1/>

# SELECT ?name ?birthdate
# WHERE {
#   ?president dbp:office ?office ;
#              foaf:name ?name ;
#              dbp:birthDate ?birthdate .
#   FILTER regex(?office, "President")
# }
# ORDER BY ?birthdate
# """

# # send the query and print the results
# results = g.query(query)
# for row in results:
#     print("%s was born on %s" % (row['name'], row['birthdate']))


qres = g.query(
    """
    SELECT DISTINCT ?resource ?label WHERE {
      SERVICE <https://dbpedia.org/sparql> {
        ?resource <http://www.w3.org/2000/01/rdf-schema#label> ?label .
        FILTER(lang(?label) = 'en')
        #VALUES#
      }
    }
    limit 10000
    """
)

for row in qres:
    print(f"{row.resource}: {row.label}")

# onto_res = URIRef(f"file://{ontology_path}#TasteAttribute")

# for s, p, o in g.triples((onto_res, None, None)):
#     print(f"{s}, {p}, {o}")
