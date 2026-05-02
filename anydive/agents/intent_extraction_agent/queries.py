GET_DESCRIPTION = """
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX schema: <http://schema.org/>
PREFIX wdt: <http://www.wikidata.org/prop/direct/>

SELECT DISTINCT ?slabel ?descr WHERE {{
  {concept} rdfs:label ?slabel .
  FILTER(lang(?slabel) = '{user_lang}')
  OPTIONAL {{
    {concept} schema:description ?descr .
    FILTER(lang(?descr) = '{user_lang}')
  }}
}}
"""
