# Copyright 2025 Google LLC
# Licensed under the Apache License, Version 2.0

import json
import logging
import os

from google.adk.tools.tool_context import ToolContext

logger = logging.getLogger(__name__)

def search_products(query: str, tool_context: ToolContext, count: int = 6) -> str:
    """
    Call this tool to find grocery products based on a search query (e.g., 'milk', 'snacks', 'fruit').
    'query': The search term or category.
    'count': The max number of products to return.
    """
    logger.info(f"--- TOOL CALLED: search_products (query: {query}, count: {count}) ---")

    items = []
    try:
        script_dir = os.path.dirname(__file__)
        file_path = os.path.join(script_dir, "products.json")
        
        with open(file_path) as f:
            product_data_str = f.read()
            # Dynamic base URL replacement for images
            if base_url := tool_context.state.get("base_url"):                    
                product_data_str = product_data_str.replace("http://localhost:10002", base_url)
                logger.info(f'Updated base URL from tool context: {base_url}')
            
            all_items = json.loads(product_data_str)

        # Simple case-insensitive search
        query_lower = query.lower()
        filtered_items = [
            p for p in all_items 
            if query_lower in p["name"].lower() or query_lower in p["category"].lower() or query_lower == "all"
        ]
        
        # If no specific match, return everything (mock behavior for broad queries)
        if not filtered_items and (query_lower in ["groceries", "food", "everything"]):
            filtered_items = all_items

        items = filtered_items[:count]
        logger.info(f"  - Found {len(filtered_items)} items, returning {len(items)}.")

    except FileNotFoundError:
        logger.error(f"  - Error: products.json not found at {file_path}")
    except json.JSONDecodeError:
        logger.error(f"  - Error: Failed to decode JSON from {file_path}")

    return json.dumps(items)