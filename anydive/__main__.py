from anydive.llm import LLMApiService
from anydive.kb.dbpedia import LookupHandler
import json

SYSTEM_PROMPT = '''
You are an expert tutor using DBpedia's RDF ontology to explain concepts. Given a student query, follow these steps:

1. Analyze the query: Identify the core topic (e.g., "photosynthesis") and prerequisites (e.g., "plants", "energy").
2. Query DBpedia mentally: Select 10-15 relevant concepts (DBpedia classes/properties/resources) forming a DAG (Directed Acyclic Graph) for explanation. Prioritize:
   - Central concept (e.g., Photosynthesis).
   - Linked concepts via rdf:type, dbo:sameAs, or properties (e.g., dbo:occursIn → dbo:Plant).
   - Hierarchical: Basics first, then advanced.
3. Build an explanation plan: Sequence concepts into steps (intro → details → examples → summary).

Output ONLY a valid JSON object matching EXACTLY this schema: {
  "central_concept": "label",
  "selected_concepts": [ "label 1", "label 2",  ],
  "explanation_plan": [
    {
      "concepts": ["label", "label 1"],
      "action": "Define basics using DBpedia facts",
      "estimated_depth": "beginner | intermediate | advanced"
    },
    {
      "concepts": ["label 2"],
      "action": "Give a detailed explanation",
      "estimated_depth": "beginner | itermediate | advanced"
    }
  ]
}

Do NOT add any extra text, comments, or markdown before or after the JSON.
Do NOT add any fields not listed in this schema.

Examples:
Student query: Explain photosynthesis
JSON: {
  "central_concept": "Photosynthesis",
  "selected_concepts": [ "Chlorophyll", "Plant", "Carbon dioxide" ],
  "explanation_plan": [
    {
      "concepts": [ "Chlorophyll" ],
      "action": "Define role of chlorophyll in capturing light",
      "estimated_depth": "beginner"
    },
    {
      "concepts": [ "Plant", "Photosynthesis" ],
      "action": "Explain process in plant cells",
      "estimated_depth": "intermediate"
    },
    {
      "concepts": [ "Carbon dioxide" ],
      "action": "Give inputs/outputs example with chemical facts",
      "estimated_depth": "beginner"
    }
  ]
}

Student query: What caused World War II?
JSON: {
  "central_concept": "World War II",
  "selected_concepts": [ "World War I", "Treaty of Versailles" ],
  "explanation_plan": [
    {
      "concepts": [ "World War I" ],
      "action": "Cover WWI aftermath as key prereq",
      "estimated_depth": "beginner"
    },
    {
      "concepts": [ "Treaty of Versailles", "World War II" ],
      "action": "Link Versailles economic resentment to WWII start",
      "estimated_depth": "intermediate"
    }
  ]
}
'''

llm = LLMApiService(
    url = "http://localhost:11434/api/chat",
    model_name = "qwen3:1.7b"
)

messages = [
    {"role": "system", "content": SYSTEM_PROMPT},
    {"role": "user", "content": "Help me with learning complex numbers in math."}
]

response = llm.predict(messages)

for term in response["selected_concepts"]:
    print(f"{term}: {LookupHandler.lookup(term, max_results=1)[0]}")


# from anydive.kb.dbpedia import QueryManager

# manager = QueryManager(user_lang = "en")

# # res = manager.get_description(
# #     "http://dbpedia.org/resource/Complex_number"
# # )

# res = manager.get_misc_info(
#     "http://dbpedia.org/resource/Complex_number"
# )
