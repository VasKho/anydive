<h1 align="center">Anydive</h1>

This project is a toy application designed to explore and demonstrate Knowledge-Augmented Generation powered by RDF ontologies LLMs. It aims to provide users with domain-specific recommendations based on their preferences, refine LLM-generated answers, and support basic dialogue for unhandled intents.

## :sparkles: Features

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>Domain recommendation:</h3>
      <p>Recommends specific domains tailored to user preferences.</p>
    </td>
    <td width="50%" valign="top">
      <h3>Knowledge augmentation:</h3>
      <p>Leverages RDF ontologies to ground LLM responses with structured knowledge, ensuring accuracy and relevance.</p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>Answer refinement:</h3>
      <p>Enhances the quality and contextuality of LLM-generated answers by integrating external knowledge.</p>
    </td>
    <td width="50%" valign="top">
      <h3>Basic dialogue support:</h3>
      <p>Handles simple conversational turns and can manage situations where predefined intents are not triggered.</p>
    </td>
  </tr>
</table>

## :white_check_mark: Installation

The project requires to connect to LLMs, so despite the below steps you need to configure URLs of thirdparty one or deploy your own. (see the [Configuration](#configuration) section)

### Local Setup

```bash
git clone https://github.com/VasKho/anydive
cd anydive
# Setup backend
uv venv && uv sync
fastapi run anydive/main.py
# Setup frontend
cd ui
npm install
npm run dev
```
  
### Docker
  
```bash
git clone https://github.com/VasKho/anydive
cd anydive
docker compose build
docker compose up
```

<h3 id="configuration">:hammer_and_wrench: Configuration</h3>
