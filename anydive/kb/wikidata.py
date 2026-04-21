import requests as rq
from SPARQLWrapper import JSON, SPARQLWrapper

PREFIXES = """
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX schema: <http://schema.org/>
PREFIX wdt: <http://www.wikidata.org/prop/direct/>
"""

GET_DESCRIPTION = """
SELECT DISTINCT ?slabel ?descr WHERE {{
  {concept} rdfs:label ?slabel .
  FILTER(lang(?slabel) = '{user_lang}')
  OPTIONAL {{
    {concept} schema:description ?descr .
    FILTER(lang(?descr) = '{user_lang}')
  }}
}}
"""

GET_SIBLINGS = """
SELECT ?siblingClass ?siblingClassLabel
  (COUNT(distinct ?parentClass) AS ?sharedParentsCount)
  (GROUP_CONCAT(DISTINCT ?parentClassLabel; SEPARATOR=",") AS ?parentClasses)
WHERE {{
  {concept} {rel} ?parentClass .
  ?siblingClass {rel} ?parentClass .
  FILTER(?siblingClass != {concept})
  FILTER(!isBlank(?siblingClass))
  ?parentClass rdfs:label ?parentClassLabel.
  FILTER(lang(?parentClassLabel) = '{user_lang}').
  ?siblingClass rdfs:label ?siblingClassLabel.
  FILTER(lang(?siblingClassLabel) = '{user_lang}')
}}
GROUP BY ?siblingClass ?siblingClassLabel
ORDER BY DESC(?sharedParentsCount)
"""

GET_FACET_OF = """
SELECT ?facet ?facetLabel
WHERE {{
  {concept} wdt:P1269 ?facet .
  ?facet rdfs:label ?facetLabel .
  FILTER(lang(?facetLabel) = '{user_lang}').
}}
"""

GET_PART_OF = """
SELECT ?part ?partLabel
WHERE {{
  {concept} wdt:P527 ?part .
  ?part rdfs:label ?partLabel .
  FILTER(lang(?partLabel) = '{user_lang}').
}}
"""


class LookupHandler:
    _URL = "https://wd-vectordb.wmcloud.org/item/query/"
    _HEADERS = {
        "Accept": "application/json",
        "User-Agent": "Anydive/1.0 Python-requests",
    }

    @staticmethod
    def lookup(query: str, max_results: int = 5) -> list[dict[str, str]]:
        resp = rq.get(
            LookupHandler._URL,
            params={
                "query": query,
                "K": max_results,
                "lang": "en",
            },
            headers=LookupHandler._HEADERS,
        ).json()

        reranked = sorted(resp, key=lambda x: x["similarity_score"])[::-1]
        return [LookupHandler._get_kv(res) for res in reranked]

    @staticmethod
    def _get_kv(res) -> dict[str, str]:
        return {
            "label": res["QID"],
            "res": f"<http://www.wikidata.org/entity/{res['QID']}>",
        }


class QueryManager:
    def __init__(self, **kwargs):
        self.sparql = SPARQLWrapper("http://query.wikidata.org/sparql")
        self.sparql.setReturnFormat(JSON)

        self.params = kwargs
        self.description_query = PREFIXES + GET_DESCRIPTION
        self.siblings_query = PREFIXES + GET_SIBLINGS
        self.facets_query = PREFIXES + GET_FACET_OF
        self.parts_query = PREFIXES + GET_PART_OF

    def get_description(self, subject: str) -> str:
        self.sparql.setQuery(
            self.description_query.format(concept=subject, **self.params)
        )
        ret = self.sparql.queryAndConvert()
        res = ret["results"]["bindings"][0]
        label = res["slabel"]["value"] if "slabel" in res else ""
        descr = res["descr"]["value"] if "descr" in res else ""
        return f"{label} {descr}"

    def get_siblings(self, subject: str, rel: str) -> list[dict[str, str]]:
        self.sparql.setQuery(
            self.siblings_query.format(concept=subject, rel=rel, **self.params)
        )
        res = self.sparql.queryAndConvert()
        ret_val = []
        for row in res["results"]["bindings"]:
            sibling = row["siblingClassLabel"]["value"]
            parents = row["parentClasses"]["value"].split(",")
            ret_val.append({sibling: parents})
        return ret_val

    def get_facets(self, subject: str) -> list[str]:
        self.sparql.setQuery(self.facets_query.format(concept=subject, **self.params))
        res = self.sparql.queryAndConvert()
        return [row["facetLabel"]["value"] for row in res["results"]["bindings"]]

    def get_parts(self, subject: str) -> list[str]:
        self.sparql.setQuery(self.parts_query.format(concept=subject, **self.params))
        res = self.sparql.queryAndConvert()
        return [row["partLabel"]["value"] for row in res["results"]["bindings"]]

    def find_domain(self, subject: str) -> dict[str, list]:
        return {
            "facets": self.get_facets(subject),
            "parts": self.get_parts(subject),
            "classes": self.get_siblings(subject, "wdt:P279"),
            "instances": self.get_siblings(subject, "wdt:P31"),
        }
