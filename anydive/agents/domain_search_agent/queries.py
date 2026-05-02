PREFIXES = """
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX schema: <http://schema.org/>
PREFIX wdt: <http://www.wikidata.org/prop/direct/>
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
