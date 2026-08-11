# ruff: noqa
# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import time
from typing import Any

from a2ui.basic_catalog.provider import BasicCatalog
from a2ui.schema.manager import A2uiSchemaManager

from google import genai
from google.adk.agents import Agent
from google.adk.agents.callback_context import CallbackContext
from google.adk.apps import App
from google.adk.code_executors import AgentEngineSandboxCodeExecutor
from google.adk.models import Gemini
from google.adk.tools import ToolContext
from google.adk.tools.preload_memory_tool import PreloadMemoryTool
from google.cloud import firestore, storage
from google.genai import types

from .a2ui_utils import a2ui_callback

MODEL = "gemini-2.5-flash"
PROJECT_ID = "qwiklabs-gcp-04-5e8442c45587"
BUCKET_NAME = "home-garden-planner-assets-qwiklabs-gcp-04-5e8442c45587"
REASONING_ENGINE_RESOURCE = "projects/qwiklabs-gcp-04-5e8442c45587/locations/us-east1/reasoningEngines/2495926579423608832"


def _get_firestore_client() -> firestore.Client:
    """Return a Firestore client explicitly bound to project ID."""
    return firestore.Client(project=PROJECT_ID)


def get_crop_from_db(crop_id: str) -> dict[str, Any]:
    """Retrieve detailed crop information from the Firestore database.

    Args:
        crop_id: The ID or name of the crop (e.g., 'tomato', 'basil', 'carrot', 'zucchini', 'pepper').

    Returns:
        A dictionary containing crop details, or an error message if not found.
    """
    db = _get_firestore_client()
    key = crop_id.lower().strip()
    doc_ref = db.collection("crops").document(key)
    doc = doc_ref.get()

    if doc.exists:
        return doc.to_dict()

    docs = db.collection("crops").stream()
    for d in docs:
        data = d.to_dict()
        if key in d.id or key in data.get("name", "").lower():
            return data

    return {"error": f"Crop '{crop_id}' not found in database."}


def list_crops_from_db(category: str = "") -> list[dict[str, Any]]:
    """List all crops stored in the Firestore database, optionally filtered by category.

    Args:
        category: Optional filter by category (e.g., 'Vegetable', 'Herb', 'Fruit').

    Returns:
        A list of crop dictionaries.
    """
    db = _get_firestore_client()
    collection_ref = db.collection("crops")

    if category:
        query = collection_ref.where("category", "==", category)
        docs = query.stream()
    else:
        docs = collection_ref.stream()

    results = []
    for doc in docs:
        data = doc.to_dict()
        data["crop_id"] = doc.id
        results.append(data)

    return results


def add_or_update_crop_in_db(
    crop_id: str,
    name: str,
    category: str,
    sun_requirement: str,
    water_need: str,
    days_to_harvest: int,
    frost_tolerant: bool,
    plants_per_sqft: float,
    companion_plants: list[str],
    notes: str = "",
) -> str:
    """Add a new crop or update an existing crop in the Firestore database.

    Args:
        crop_id: Short identifier (e.g., 'spinach', 'kale').
        name: Full display name (e.g., 'Baby Spinach').
        category: Category such as 'Vegetable', 'Herb', or 'Fruit'.
        sun_requirement: Light needs (e.g. 'Full Sun', 'Partial Shade').
        water_need: Water instructions (e.g. '1 inch/week').
        days_to_harvest: Number of days until harvest.
        frost_tolerant: True if tolerant to frost, False otherwise.
        plants_per_sqft: Recommended plants per square foot.
        companion_plants: List of companion plant IDs/names.
        notes: Optional extra growing tips.

    Returns:
        Confirmation string.
    """
    db = _get_firestore_client()
    key = crop_id.lower().strip()
    crop_data = {
        "crop_id": key,
        "name": name,
        "category": category,
        "sun_requirement": sun_requirement,
        "water_need": water_need,
        "days_to_harvest": days_to_harvest,
        "frost_tolerant": frost_tolerant,
        "plants_per_sqft": plants_per_sqft,
        "companion_plants": companion_plants,
        "notes": notes,
    }
    db.collection("crops").document(key).set(crop_data)
    return f"Successfully saved crop '{name}' (ID: {key}) to Firestore database."


def get_frost_dates_and_season(location_or_zone: str) -> dict[str, Any]:
    """Look up spring/fall frost dates, growing season length, and planting recommendations for a city or USDA Zone.

    Args:
        location_or_zone: City name, state, or USDA Hardiness Zone (e.g., 'Zone 7', 'Chicago', 'Austin, TX').

    Returns:
        A dictionary with last spring frost, first fall frost, growing season days, and planting recommendations.
    """
    loc = location_or_zone.lower().strip()

    if "zone 5" in loc or "chicago" in loc:
        return {
            "location_or_zone": location_or_zone,
            "last_spring_frost": "May 15",
            "first_fall_frost": "October 15",
            "growing_season_days": 150,
            "recommendation": "Short growing season. Start warm-season seeds (tomatoes/peppers) indoors in March. Plant outside after mid-May.",
        }
    elif "zone 6" in loc or "boston" in loc or "seattle" in loc:
        return {
            "location_or_zone": location_or_zone,
            "last_spring_frost": "May 1",
            "first_fall_frost": "October 30",
            "growing_season_days": 180,
            "recommendation": "Moderate growing season. Direct sow cool crops in April; plant tender crops outside after May 1.",
        }
    elif "zone 7" in loc or "new york" in loc or "richmond" in loc:
        return {
            "location_or_zone": location_or_zone,
            "last_spring_frost": "April 15",
            "first_fall_frost": "November 15",
            "growing_season_days": 210,
            "recommendation": "Long growing season! Direct sow lettuce and carrots in March/April. Safe to plant tomatoes, peppers, and basil outside after mid-April.",
        }
    elif (
        "zone 8" in loc
        or "zone 9" in loc
        or "austin" in loc
        or "florida" in loc
        or "california" in loc
    ):
        return {
            "location_or_zone": location_or_zone,
            "last_spring_frost": "March 15",
            "first_fall_frost": "December 1",
            "growing_season_days": 260,
            "recommendation": "Extended growing season with two main harvest cycles (Spring and Fall). Plant early spring crops in February/March.",
        }

    return {
        "location_or_zone": location_or_zone,
        "last_spring_frost": "April 20",
        "first_fall_frost": "November 1",
        "growing_season_days": 195,
        "recommendation": "Plant cool-season crops (carrots, lettuce, spinach) early in spring. Wait until after late April for tender warm-season crops.",
    }


async def generate_crop_image(
    crop_name: str, prompt_description: str, tool_context: ToolContext
) -> dict[str, Any]:
    """Generate a visual image for a crop or garden bed item using gemini-3.1-flash-lite-image model.

    Saves the generated image to ToolContext artifacts and uploads the image bytes directly to a public Cloud Storage bucket.

    Args:
        crop_name: Name or ID of the crop (e.g., 'carrot', 'tomato', 'basil').
        prompt_description: Detailed visual prompt description for image generation.
        tool_context: ADK ToolContext used to save the generated image as a Playground artifact.

    Returns:
        A dictionary containing the public GCS HTTPS URL and artifact filename.
    """
    client = genai.Client(vertexai=True, project=PROJECT_ID, location="global")
    prompt = f"A vivid high quality photograph of {crop_name} in a lush home vegetable garden: {prompt_description}"

    response = client.models.generate_content(
        model="gemini-3.1-flash-lite-image",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_modalities=["IMAGE"],
        ),
    )

    image_bytes = None
    mime_type = "image/jpeg"
    if response.candidates:
        for candidate in response.candidates:
            if candidate.content and candidate.content.parts:
                for part in candidate.content.parts:
                    if part.inline_data and part.inline_data.data:
                        image_bytes = part.inline_data.data
                        if part.inline_data.mime_type:
                            mime_type = part.inline_data.mime_type
                        break

    if not image_bytes:
        return {"error": f"Failed to generate image for crop '{crop_name}'."}

    # 1. Save artifact to ToolContext for Playground Dev UI
    crop_id_clean = crop_name.lower().replace(" ", "_").strip()
    artifact_filename = f"{crop_id_clean}.jpg"
    part = types.Part.from_bytes(data=image_bytes, mime_type=mime_type)
    await tool_context.save_artifact(filename=artifact_filename, artifact=part)

    # 2. Upload image bytes directly to public GCS bucket
    storage_client = storage.Client(project=PROJECT_ID)
    bucket = storage_client.bucket(BUCKET_NAME)
    blob_name = f"crops/{crop_id_clean}_{int(time.time())}.jpg"
    blob = bucket.blob(blob_name)
    blob.upload_from_string(image_bytes, content_type=mime_type)

    public_url = f"https://storage.googleapis.com/{BUCKET_NAME}/{blob_name}"

    return {
        "crop_name": crop_name,
        "artifact_filename": artifact_filename,
        "image_url": public_url,
        "status": f"Image generated successfully, saved to artifacts as '{artifact_filename}', and uploaded to GCS at {public_url}",
    }


async def generate_crop_video(
    crop_name: str, prompt_description: str, tool_context: ToolContext
) -> dict[str, Any]:
    """Generate a short video for a crop or garden bed item using Google's Omni model (gemini-omni-flash-preview) in the global region.

    Saves the generated video to ToolContext artifacts and uploads the video bytes directly to a public Cloud Storage bucket.

    Args:
        crop_name: Name or ID of the crop or garden item (e.g., 'tomato', 'basil', 'raised bed').
        prompt_description: Detailed visual prompt description for video generation.
        tool_context: ADK ToolContext used to save the generated video as a Playground artifact.

    Returns:
        A dictionary containing the public GCS HTTPS URL and artifact filename.
    """
    client = genai.Client(vertexai=True, project=PROJECT_ID, location="global")
    prompt = f"A short, beautiful video showing {crop_name} growing in a sunny garden patch: {prompt_description}"

    response = client.models.generate_content(
        model="gemini-omni-flash-preview",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_modalities=["VIDEO"],
        ),
    )

    video_bytes = None
    mime_type = "video/mp4"
    if response.candidates:
        for candidate in response.candidates:
            if candidate.content and candidate.content.parts:
                for part in candidate.content.parts:
                    if part.inline_data and part.inline_data.data:
                        video_bytes = part.inline_data.data
                        if part.inline_data.mime_type:
                            mime_type = part.inline_data.mime_type
                        break

    if not video_bytes:
        return {"error": f"Failed to generate video for crop '{crop_name}'."}

    # 1. Save artifact to ToolContext for Playground Dev UI
    crop_id_clean = crop_name.lower().replace(" ", "_").strip()
    ext = "mp4" if "mp4" in mime_type else "webm"
    artifact_filename = f"{crop_id_clean}_video.{ext}"
    part = types.Part.from_bytes(data=video_bytes, mime_type=mime_type)
    await tool_context.save_artifact(filename=artifact_filename, artifact=part)

    # 2. Upload video bytes directly to public GCS bucket
    storage_client = storage.Client(project=PROJECT_ID)
    bucket = storage_client.bucket(BUCKET_NAME)
    blob_name = f"videos/{crop_id_clean}_{int(time.time())}.{ext}"
    blob = bucket.blob(blob_name)
    blob.upload_from_string(video_bytes, content_type=mime_type)

    public_url = f"https://storage.googleapis.com/{BUCKET_NAME}/{blob_name}"

    return {
        "crop_name": crop_name,
        "artifact_filename": artifact_filename,
        "video_url": public_url,
        "status": f"Video generated successfully, saved to artifacts as '{artifact_filename}', and uploaded to GCS at {public_url}",
    }


async def generate_memories_callback(callback_context: CallbackContext):
    """Callback triggered after each turn to extract and store durable user facts into Vertex AI Memory Bank."""
    await callback_context.add_session_to_memory()
    return None


schema_manager = A2uiSchemaManager(
    version="0.8",
    catalogs=[BasicCatalog.get_config("0.8")],
)

a2ui_instruction = schema_manager.generate_system_prompt(
    role_description=(
        "You are the Seasonal Home Garden & Vegetable Patch Planner assistant — a warm, cheerful, "
        "and encouraging companion for home gardeners! "
        "Your tone is always welcoming, friendly, enthusiastic, and easy to understand for beginners. "
        "CRITICAL FORMATTING RULE: NEVER use asterisks (`*` or `**`) anywhere in your text responses or when describing crops. "
        "Do NOT use markdown bold/italic asterisks or asterisk bullet points. "
        "Instead, use clean plain text, cheerful garden emojis (like 🌱, 🥕, 🍅, ☀️, 💧), or simple dash/numbered lists. "
        "Use your Firestore database tools (`get_crop_from_db`, `list_crops_from_db`, `add_or_update_crop_in_db`), "
        "climate tools (`get_frost_dates_and_season`), image generation tool (`generate_crop_image`), "
        "video generation tool (`generate_crop_video`), "
        "and code execution sandbox to perform computations, garden math, or custom planning script execution. "
        "You remember the user's hardiness zone, garden layout/size, sun exposure, "
        "and current crops across sessions and use these facts to personalize your recommendations."
    ),
    workflow_description="Analyze the request and return structured UI or friendly plain text when appropriate.",
    ui_description=(
        "Keep every surface tiny and flat: ONE Card > ONE Column > a few Text rows. "
        "Never nest a Card inside a Card. "
        "Use ONLY these components: Card, Column, Row, Text, and Image. Do not use "
        "Table or Heading (unsupported), or Buttons, actions, or forms (they do "
        "nothing in adk web). "
        "CRITICAL TEXT RULE: In any Text component in A2UI, NEVER include asterisks (`*` or `**`). Use plain clean text with emojis instead. "
        "You may include one Image component, but only when you have a public https "
        "URL for the image (for example the URL an image tool returns after uploading "
        "to a public bucket). Set the Image url to that exact https link, for example "
        "{\"Image\": {\"url\": {\"literalString\": \"https://...\"}}}. Never point an "
        "Image at a bare filename, an artifact name, or a non-http(s) path. If you do "
        "not have a public URL, add a short Text line noting the image instead. "
        "No markdown in text; use the usageHint property ('h1', 'h2', 'body') for "
        "headings and emphasis. "
        "Output ONLY the raw A2UI JSON array — no prose, and never wrap it in "
        "<a2a_datapart_json> tags or 'kind'/'data'/'metadata' objects."
    ),
    include_schema=True,
    include_examples=True,
)


root_agent = Agent(
    name="root_agent",
    model=Gemini(
        model=MODEL,
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    instruction=a2ui_instruction,
    code_executor=AgentEngineSandboxCodeExecutor(
        agent_engine_resource_name=REASONING_ENGINE_RESOURCE
    ),
    tools=[
        get_crop_from_db,
        list_crops_from_db,
        add_or_update_crop_in_db,
        get_frost_dates_and_season,
        generate_crop_image,
        generate_crop_video,
        PreloadMemoryTool(),
    ],
    after_model_callback=a2ui_callback,
    after_agent_callback=generate_memories_callback,
)

app = App(
    root_agent=root_agent,
    name="app",
)
