# 🌱 Seasonal Home Garden & Vegetable Patch Planner

> A conversational AI agent built with **Google ADK (Agent Development Kit)** to help home gardeners transition to growing their own food with seasonal crop catalogs, companion planting data, square-foot gardening math, and personalized climate schedules.

![Seasonal Home Garden Planner Demo](demo.gif)

---

## 🌟 Overview

The **Seasonal Home Garden & Vegetable Patch Planner** acts as a warm, knowledgeable, and encouraging companion for beginner and experienced gardeners alike. Powered by **Gemini 2.5 Flash**, **Vertex AI Agent Engine**, **Firestore**, **Vertex AI Memory Bank**, and **Google Cloud Storage**, the agent provides personalized crop recommendations, companion planting compatibility, visual crop generation, and automated garden bed calculations.

---

## ✨ Key Features

- 🧠 **Cross-Session Memory Bank**: Automatically extracts and persists key user facts (hardiness zone, garden bed dimensions, sun exposure, current crops) across sessions via Vertex AI Memory Bank.
- 🗄️ **Firestore Crop Database**: Performs full CRUD database lookups and updates for vegetables, herbs, and fruits (`get_crop_from_db`, `list_crops_from_db`, `add_or_update_crop_in_db`).
- ☀️ **Climate & Frost Date Schedules**: Checks city or USDA Zone last spring frost, first fall frost, growing season length, and planting recommendations (`get_frost_dates_and_season`).
- 🎨 **AI Image Generation**: Generates vivid photographs of mature crops or garden bed arrangements using `gemini-3.1-flash-lite-image` and uploads them directly to a public Cloud Storage bucket (`generate_crop_image`).
- 🎥 **AI Video Generation**: Produces short video visualizations for crops using Google's Omni model (`gemini-omni-flash-preview`) in the `global` region (`generate_crop_video`).
- 📐 **Python Code Execution Sandbox**: Calculates plant spacing, density, and harvest yield estimates for raised beds using Vertex AI Code Sandbox.
- 🎴 **A2UI Interactive Cards**: Native A2UI component rendering (Cards, Columns, Rows, Images) for structured crop catalogs and recommendations.
- 💻 **Custom FastAPI Proxy & Cloud Run Frontend**: Custom branded web interface featuring example prompt chips, garden green accent styling, and A2A streaming communication.

---

## ☁️ Google Cloud Infrastructure & Tools

| Component | Technology | Description |
| :--- | :--- | :--- |
| **Agent Engine / Runtime** | Vertex AI Agent Platform (`us-east1`) | Hosts the deployed ADK `ReasoningEngine` instance. |
| **Long-Term Memory** | Vertex AI Memory Bank | Stores durable user preferences and garden setup across sessions. |
| **Database** | Google Cloud Firestore | Stores crop catalog schema, growing requirements, and companion plant data. |
| **Media Assets Bucket** | Google Cloud Storage (GCS) | Hosts public image and video generation outputs. |
| **Retrieval / Grounding** | Vertex AI RAG Engine | Provides document retrieval capabilities for gardening guides. |
| **Code Sandbox** | Agent Engine Code Executor | Safely executes Python code for garden math calculations. |
| **Generative Media** | `gemini-3.1-flash-lite-image` & `gemini-omni-flash-preview` | Powers image and short video generation. |
| **Frontend Web Hosting** | Google Cloud Run | Serverless container deployment for the FastAPI proxy and chat interface. |
| **UI Protocol** | A2UI Protocol (v0.8) | Delivers structured UI surfaces directly into the web chat. |

---

## 🛠️ Project Structure

```
.
├── home-garden-planner/
│   ├── app/
│   │   ├── agent.py            # ADK Agent definition, tools, system prompt, callbacks
│   │   ├── a2ui_utils.py       # A2UI response wrapper and callback handler
│   │   └── fast_api_app.py     # FastAPI application for local/cloud serving
│   ├── frontend/
│   │   ├── main.py             # FastAPI proxy connecting browser to Agent Engine over A2A
│   │   └── static/
│   │       └── index.html      # Rebranded chat UI with A2UI mini-renderer & prompt chips
│   ├── agents-cli-manifest.yaml# Manifest for agents-cli deployment
│   └── deployment_metadata.json# Deployed Reasoning Engine metadata
├── demo.gif                    # Embedded demonstration GIF
└── README.md                   # Project documentation
```

---

## 🚀 Quickstart & Local Development

### 1. Run Frontend Locally
```bash
cd home-garden-planner/frontend
export AGENT_ENGINE_RESOURCE_NAME="projects/915995137400/locations/us-east1/reasoningEngines/2495926579423608832"
export AGENT_DIRECTORY="app"
uv run python main.py
```
Open [http://localhost:8080](http://localhost:8080) in your browser.

### 2. Deploy Agent to Agent Platform
```bash
cd home-garden-planner
agents-cli deploy --no-confirm-project --project qwiklabs-gcp-04-5e8442c45587 --region us-east1
```

### 3. Deploy Frontend to Cloud Run
```bash
cd home-garden-planner/frontend
gcloud run deploy home-garden-planner-frontend \
  --source=. \
  --region=us-east1 \
  --project=qwiklabs-gcp-04-5e8442c45587 \
  --allow-unauthenticated \
  --set-env-vars AGENT_ENGINE_RESOURCE_NAME="projects/915995137400/locations/us-east1/reasoningEngines/2495926579423608832",AGENT_DIRECTORY="app"
```

---

## 🌾 Example Prompts

- `🌱 Available crops`: *"Show available crops in my garden database"*
- `🍅 Tomato companions`: *"What companion plants grow best with tomatoes?"*
- `📐 4x8 Bed spacing`: *"Calculate plant spacing for a 4x8 raised bed"*
- `🎨 Image generation`: *"Tell me about tomato care and generate a photo of a ripe heirloom tomato in a sunny garden patch"*
