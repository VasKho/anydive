from rdflib import Graph, URIRef, Namespace
from rdflib.namespace import RDFS, OWL
from rdflib.plugins.sparql import prepareQuery

import requests as rq
import re

class LookupHandler:
    _URL = 'http://lookup.dbpedia.org/api/search'

    @staticmethod
    def lookup(query: str, max_results: int = 5) -> list[str]:
        resp = rq.get(LookupHandler._URL, params={
            'format': 'JSON',
            'query': query,
            'maxResults': max_results
        }).json()

        return [LookupHandler._get_kv(res) for res in resp['docs']]

    @staticmethod
    def _get_kv(res):
        return {
            "label": re.sub(r'<[^>]+>', "", res['label'][0]),
            "res": res['resource'],
        }


class QueryManager:
    def __init__(self, **kwargs):
        self.g = Graph()

        ns = {
            "rdfs": RDFS,
            "dbo": Namespace("http://dbpedia.org/ontology/"),
            "dbp": Namespace("http://dbpedia.org/property/"),
            "owl": OWL
        }

        self.description_query = prepareQuery(
            f"""
            SELECT DISTINCT ?slabel ?descr WHERE {{
              SERVICE <https://dbpedia.org/sparql> {{
                ?s rdfs:label ?slabel .
                FILTER(lang(?slabel) = '{kwargs['user_lang']}')
                ?s dbo:description ?descr .
                FILTER(lang(?descr) = '{kwargs['user_lang']}')
              }}
            }}""", initNs=ns)

        self.misc_query = prepareQuery(
            f"""
            SELECT DISTINCT ?p ?plabel ?o ?olabel WHERE {{
              SERVICE <https://dbpedia.org/sparql> {{
                ?s ?p ?o .
                FILTER (
                  ?p != dbo:description &&
                  ?p != rdfs:label &&
                  ?p != dbp:wikiPageUsesTemplate &&
                  ?p != dbo:wikiPageWikiLink &&
                  ?p != owl:sameAs)
                OPTIONAL {{
                  ?p rdfs:label ?plabel .
                  FILTER(lang(?plabel) = '{kwargs['user_lang']}')
                }}
                OPTIONAL {{
                  ?o rdfs:label ?olabel .
                  FILTER(lang(?olabel) = '{kwargs['user_lang']}')
                }}
              }}
            }}""", initNs=ns)

    def get_description(self, subject: str) -> str:
        res = self.g.query(self.description_query, initBindings={
            's': URIRef(subject)
        })
        res = [row for row in res][0]
        return f"{res.slabel} - {res.descr}"

    def get_misc_info(self, subject: str) -> dict[str, list[str]]:
        res = self.g.query(self.misc_query, initBindings={
            's': URIRef(subject)
        })
        retval = {}
        for row in res:
            p = str(row.plabel) if row.plabel is not None else str(row.p)
            o = str(row.olabel) if row.olabel is not None else str(row.o)
            if p in retval:
                retval[p].append(o)
            else:
                retval.update({p: [o]})
        import json
        print(json.dumps(retval, indent=2))
        return retval
