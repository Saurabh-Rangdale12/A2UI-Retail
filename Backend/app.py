# Copyright 2025 Google LLC
# Licensed under the Apache License, Version 2.0

import logging
import os
import click
import uvicorn
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from starlette.staticfiles import StaticFiles

from a2a.server.apps import A2AStarletteApplication
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import AgentCapabilities, AgentCard, AgentSkill
from a2ui.a2ui_extension import get_a2ui_agent_extension

from agent import RetailAgent
from agent_executor import RetailAgentExecutor

load_dotenv()
logging.basicConfig(level=logging.INFO)

@click.command()
@click.option("--host", default="localhost")
@click.option("--port", default=10002)
def main(host, port):
    if not os.getenv("GEMINI_API_KEY") and not os.getenv("GOOGLE_GENAI_USE_VERTEXAI"):
        print("Error: Set GEMINI_API_KEY")
        exit(1)

    capabilities = AgentCapabilities(streaming=True, extensions=[get_a2ui_agent_extension()])
    
    skill = AgentSkill(
        id="shop_groceries",
        name="Grocery Shopper",
        description="Finds products and manages cart.",
        tags=["retail", "shopping"],
        examples=["Find me milk and eggs"]
    )

    base_url = f"http://{host}:{port}"
    
    # Define Agent Card
    agent_card = AgentCard(
        name="Blinkit Clone Agent",
        description="A super-fast grocery shopping agent.",
        url=base_url,
        version="1.0.0",
        default_input_modes=RetailAgent.SUPPORTED_CONTENT_TYPES,
        default_output_modes=RetailAgent.SUPPORTED_CONTENT_TYPES,
        capabilities=capabilities,
        skills=[skill],
    )

    executor = RetailAgentExecutor(base_url=base_url)
    handler = DefaultRequestHandler(agent_executor=executor, task_store=InMemoryTaskStore())
    server = A2AStarletteApplication(agent_card=agent_card, http_handler=handler)
    
    app = server.build()
    app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
    
    # Ensure you have a folder named 'images' with the .jpeg files referenced in products.json
    app.mount("/static", StaticFiles(directory="images"), name="static")

    uvicorn.run(app, host=host, port=port)

if __name__ == "__main__":
    main()