# from anydive.kb.dbpedia import LookupHandler
# from anydive.session import TutoringSession

# session = TutoringSession("Help me with learning complex numbers in math.")

# session.learn()


# manager = QueryManager(user_lang = "en")

# res = manager.get_description(
#     "http://dbpedia.org/resource/Complex_number"
# )

# res = manager.get_misc_info(
#     "http://dbpedia.org/resource/Complex_number"
# )


from owlready2 import *

onto = get_ontology(".ontologies/ontomathpro.owl").load()

# qres = list(default_world.sparql("""
# SELECT DISTINCT ?resource ?label WHERE {
#   ?resource <http://www.w3.org/2000/01/rdf-schema#label> ?label .
#   FILTER(lang(?label) = 'en')
# }"""))

# for l in qres:
#     print(l[0].iri)

# for e in onto.search(label = "*"):
#     print(f'{e.iri}: {e.label.en}')

cn = onto.search(label="Real number")[0]

triples = list(onto.get_triples(cn.storid, None, None))
print(triples)
