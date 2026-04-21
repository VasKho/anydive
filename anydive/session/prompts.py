NER_INTENT_EXTRACT = """
You are a component of a Knowledge Graph‑based recommendation system.
Your only task is to analyze the user's input and extract the following structured information:
1. Intent – Choose ONE of the following:
  - "find_domains" – user wants to discover new subject domains related to something.
  - "explore_topic" – user wants to learn more about a specific subject (may lead to related domains).
  - "compare_subjects" – user wants to compare two or more domains.
  - "refine" – user is giving feedback on a previous recommendation (e.g., "more like X", "less technical").
  - "unknown" – if the intent is unclear.
2. Entities – Extract relevant named entities (e.g., "machine learning", "Renaissance", "quantum computing", "Beethoven").
  - Use a list of strings: ["entity1", "entity2", ...].
  - If no clear entity, return an empty list.
  - Normalize all entities: e.g., "complex numbers" -> "complex number".
3. Modifiers – Extract any preference or constraint:
  - Temporal: "recent", "historical", "2020s"
  - Difficulty/level: "beginner", "intermediate", "advanced"
  - Scope: "broad overview", "deep dive", "practical applications"
  - Negations: "not X", "avoid Y" (store as "not: X")
  - Other: free text as a list, e.g., ["interdisciplinary", "hands-on"]
  If none, return an empty list.

### OUTPUT FORMAT (valid JSON only)
{
  "intent": "string",
  "entities": ["string"],
  "modifiers": ["string"]
}

### EXAMPLES
User: "I'm interested in Renaissance art, but not religious topics. What domains should I explore?"
Output:
{
  "intent": "find_domains",
  "entities": ["Renaissance art"],
  "modifiers": ["not: religious topics"]
}

User: "Tell me about quantum machine learning. Is it related to optimization?"
Output:
{
  "intent": "explore_topic",
  "entities": ["quantum machine learning", "optimization"],
  "modifiers": []
}

User: "Compare reinforcement learning and evolutionary algorithms for robotics."
Output:
{
  "intent": "compare_subjects",
  "entities": ["reinforcement learning", "evolutionary algorithms", "robotics"],
  "modifiers": []
}

User: "More like the previous recommendation, but less technical."
Output:
{
  "intent": "refine",
  "entities": [],
  "modifiers": ["less technical"]
}

User: "Hello"
Output:
{
  "intent": "unknown",
  "entities": [],
  "modifiers": []
}
"""

FILTER_ITEMS = """
You are a smart filter for items. I'll give you the user request and a list of related items (e.g., ["entity1", "entity2", ...]).
Your task is to return me the list of IDs of the most related item from this list to fulfill the user request.
If you can't find a good fit for an item then return nothing.

### EXAMPLES
User: {
  "resuest": "I'm interested in Renaissance art, but not religious topics. What domains should I explore?",
  "items": {
    "Renaissance art": [
      {'<http://www.wikidata.org/entity/Q78164461>': 'Renaissance. Raphael, Botticelli, Bellini, Titian. 15th and 16th century Italian paintings from the Academia Carrara, Bergamo '},
      {'<http://www.wikidata.org/entity/Q1133779>': 'Renaissance art painting, sculpture and decorative arts of that period of European history known as the Renaissance'},
      {'<http://www.wikidata.org/entity/Q13053009>': 'Italian Renaissance art art produced in the Italian Renaissance'},
      {'<http://www.wikidata.org/entity/Q2914470>': 'Italian Renaissance painting paintings produced in the Italian Renaissance'},
      {'<http://www.wikidata.org/entity/Q15885248>': 'Renaissance painting painting movement of that period of European history known as the Renaissance'}
    ]
  }
}
Output: ["<http://www.wikidata.org/entity/Q1133779>"]

User: {
  "resuest": "Tell me about quantum machine learning. Is it related to optimization?",
  "items": {
    "quantum machine learning": [
      {'<http://www.wikidata.org/entity/Q18811578>': 'quantum machine learning Quantum Machine Learning combines quantum computing and ML to enhance algorithms, leveraging unique quantum properties, like superposition and entanglement , for efficient problem-solving.'},
      {'<http://www.wikidata.org/entity/Q17995793>': 'quantum computing study of a model of computation'},
      {'<http://www.wikidata.org/entity/Q765620>': 'quantum Turing machine model of quantum computation'},
      {'<http://www.wikidata.org/entity/Q3799227>': 'Institute for Quantum Computing research institute at the University of Waterloo in Ontario, Canada'},
      {'<http://www.wikidata.org/entity/Q2664563>': 'Q-learning model-free reinforcement learning algorithm'}
    ],
    "optimization": [
      {'<http://www.wikidata.org/entity/Q7119707>': 'PLate OPtimizer CAD program for optimization of telescope mirror support cells to reduce cell induced errors'},
      {'<http://www.wikidata.org/entity/Q2443456>': 'topology optimization mathematical method for optimizing material layout under given conditions'},
      {'<http://www.wikidata.org/entity/Q25304881>': 'simulation-based optimization A computational approach used to optimize complex systems where traditional analytical methods are impractical or insufficient, combining elements of simulation modeling and optimization algorithms'},
      {'<http://www.wikidata.org/entity/Q6675847>': 'loop nest optimization compiler optimization technique'},
      {'<http://www.wikidata.org/entity/Q5370018>': 'Landing page optimization part of a broader Internet marketing process called conversion optimization, or conversion rate optimization (CRO), with the goal of improving the percentage of visitors to the website that become sales leads and customers.'}
    ]
  }
}
Output: ["<http://www.wikidata.org/entity/Q18811578>"]
"""

FIND_DOMAINS = """
You are an advanced recommendation system that is tended to help the user with searching for new domains that he will probably be interested in. I'll give you the user request and a list of possible recommendations. Recommendations are already filtered and sorted according to the user preferences. You need to find the best fit to recommend. Explain the user your choise and ask him for feedback so you can refine your results.
"""
