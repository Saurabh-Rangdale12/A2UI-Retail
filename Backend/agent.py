# Copyright 2025 Google LLC
# Licensed under the Apache License, Version 2.0

import json
import logging
import os
from collections.abc import AsyncIterable
from typing import Any
import jsonschema

from google.adk.agents.llm_agent import LlmAgent
from google.adk.artifacts import InMemoryArtifactService
from google.adk.memory.in_memory_memory_service import InMemoryMemoryService
from google.adk.models.lite_llm import LiteLlm
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

# Import Schema from wherever you stored it (prompt_builder or separate file)
from schema import A2UI_SCHEMA 
from prompt_builder import (
    RETAIL_UI_EXAMPLES,
    get_text_prompt,
    get_ui_prompt,
)
from tools import search_products

logger = logging.getLogger(__name__)

AGENT_INSTRUCTION = """
    You are a Blinkit-style shopping assistant.
    1.  **Search:** Call `search_products` based on user query.
    2.  **Display:** Use the A2UI examples. Split results into two columns for the Grid.
    3.  **Checkout:** When an item is added, show the checkout form.
    4.  **Confirm:** Show the confirmation card after order placement.
"""

class RetailAgent:
    """An agent that helps buy groceries."""

    SUPPORTED_CONTENT_TYPES = ["text", "text/plain"]

    def __init__(self, base_url: str, use_ui: bool = False):
        self.base_url = base_url
        self.use_ui = use_ui
        self._agent = self._build_agent(use_ui)
        self._user_id = "retail_user"
        self._runner = Runner(
            app_name=self._agent.name,
            agent=self._agent,
            artifact_service=InMemoryArtifactService(),
            session_service=InMemorySessionService(),
            memory_service=InMemoryMemoryService(),
        )

        try:
            single_schema = json.loads(A2UI_SCHEMA)
            self.a2ui_schema_object = {"type": "array", "items": single_schema}
        except Exception as e:
            logger.error(f"Schema Error: {e}")
            self.a2ui_schema_object = None

    def get_processing_message(self) -> str:
        return "Checking inventory..."

    def _build_agent(self, use_ui: bool) -> LlmAgent:
        LITELLM_MODEL = os.getenv("LITELLM_MODEL", "gemini/gemini-2.5-flash")
        
        if use_ui:
            instruction = AGENT_INSTRUCTION + get_ui_prompt(self.base_url, RETAIL_UI_EXAMPLES)
        else:
            instruction = get_text_prompt()

        return LlmAgent(
            model=LiteLlm(model=LITELLM_MODEL),
            name="retail_agent",
            description="Shopping assistant.",
            instruction=instruction,
            tools=[search_products],
        )

    async def stream(self, query, session_id) -> AsyncIterable[dict[str, Any]]:
        session_state = {"base_url": self.base_url}
        
        # Ensure session
        session = await self._runner.session_service.get_session(
            app_name=self._agent.name, user_id=self._user_id, session_id=session_id
        )
        if session is None:
            session = await self._runner.session_service.create_session(
                app_name=self._agent.name, user_id=self._user_id, state=session_state, session_id=session_id
            )
        elif "base_url" not in session.state:
            session.state["base_url"] = self.base_url

        current_query_text = query
        max_retries = 1
        attempt = 0

        while attempt <= max_retries:
            attempt += 1
            current_message = types.Content(
                role="user", parts=[types.Part.from_text(text=current_query_text)]
            )
            final_response = None

            async for event in self._runner.run_async(
                user_id=self._user_id, session_id=session.id, new_message=current_message
            ):
                if event.is_final_response() and event.content:
                    final_response = "\n".join([p.text for p in event.content.parts if p.text])
                else:
                    yield {"is_task_complete": False, "updates": self.get_processing_message()}

            if not final_response:
                if attempt <= max_retries: continue
                yield {"is_task_complete": True, "content": "Error processing request."}
                return

            # Validation Logic
            is_valid = True
            if self.use_ui:
                try:
                    if "---a2ui_JSON---" not in final_response: raise ValueError("No delimiter")
                    _, json_str = final_response.split("---a2ui_JSON---", 1)
                    json_data = json.loads(json_str.strip().lstrip("```json").rstrip("```").strip())
                    jsonschema.validate(instance=json_data, schema=self.a2ui_schema_object)
                except Exception as e:
                    logger.warning(f"Validation failed: {e}")
                    is_valid = False
                    current_query_text = f"Invalid JSON. Fix this error: {e}. Retry original: {query}"

            if is_valid:
                yield {"is_task_complete": True, "content": final_response}
                return