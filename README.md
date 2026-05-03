<h1 align="center">Anydive</h1>

This project is a toy application designed to explore and demonstrate Knowledge-Augmented Generation powered by RDF ontologies LLMs. It aims to provide users with domain-specific recommendations based on their preferences, refine LLM-generated answers, and support basic dialogue for unhandled intents.

## :sparkles: Features

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>:thinking: Domain recommendation:</h3>
      <p>Recommends specific domains tailored to user preferences.</p>
    </td>
    <td width="50%" valign="top">
      <h3>:monocle_face: Knowledge augmentation:</h3>
      <p>Leverages RDF ontologies to ground LLM responses with structured knowledge, ensuring accuracy and relevance.</p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>:repeat: Answer refinement:</h3>
      <p>Enhances the quality and contextuality of LLM-generated answers by integrating external knowledge.</p>
    </td>
    <td width="50%" valign="top">
      <h3>:performing_arts: Basic dialogue support:</h3>
      <p>Handles simple conversational turns and can manage situations where predefined intents are not triggered.</p>
    </td>
  </tr>
</table>

## :white_check_mark: Installation

The project requires to connect to LLMs, so despite the below steps you need to configure urls of thirdparty one or deploy your own. (see the [Configuration](#configuration) section)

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

<details>
  <summary>Note on docker setup with local models</summary>
  If you're using deocker setup and decide to use self-hosted local models then you might encounter networking troubles with docker, since you will need to request localhost from backend running in docker.
  
  In such case you will need to use the following host in `.env` file
  ```bash
  LLM_SERVICE_URL="http://host.docker.internal:8080"
  RERANKER_URL="http://host.docker.internal:8888"
  ```
</details>

<h2 id="configuration">:hammer_and_wrench: Configuration</h2>

The project is configured via `.env` file all available options are described below:

```bash
# Public url of application backend
ANYDIVE_API_URL="http://localhost:8000"

# Urls to connect to llm services and used model names
LLM_SERVICE_URL="http://localhost:8080"
LLM_MODEL_NAME="qwen35-2b"

RERANKER_URL="http://localhost:8888"
RERANKER_MODEL_NAME="bge-reranker"

# Path to database file
DB_PATH="anydive.db"
# Set to anything if you want to disable /docs and /redocs endpoints
DISABLE_DOCS=true
# Set log level of backend (default: info)
# debug | info | warning | error | critical
LOG_LEVEL=info
```

## Language models being used

Currently project uses two main classes of language models: general-purpose LLM and reranker. All these must use OpenAI compatible API.

The project was tested locally with [Qwen3.5-2B](https://huggingface.co/unsloth/Qwen3.5-2B-GGUF) in Q4_K_M quantization as general-purpose model and [bge-reranker-v2-m3](https://huggingface.co/gpustack/bge-reranker-v2-m3-GGUF) in the same quantization.

<details>
  <summary>Local deployment with llama-cpp</summary>
  
  ```bash
  # Qwen3.5-2B
  llama-server -m Qwen3.5-2B-Q4_K_M.gguf \
    -a qwen35-2b \
    --top-k 20 \
    --top-p 0.95
    
  # bge-reranker
  llama-server -m bge-reranker-v2-m3-Q4_K_M.gguf \
    -a bge-reranker \
    --port 8888 \
    --rerank
  ```
</details>
