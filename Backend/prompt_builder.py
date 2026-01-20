# Copyright 2025 Google LLC
# Licensed under the Apache License, Version 2.0

# Reuse the Schema from the original file (omitted here for brevity, assume import or copy-paste)
# In a real project, put A2UI_SCHEMA in a shared `schema.py` file.
from schema import A2UI_SCHEMA 

RETAIL_UI_EXAMPLES = """
---BEGIN PRODUCT_GRID_EXAMPLE---
[
  {{ "beginRendering": {{ "surfaceId": "shop-surface", "root": "root-column", "styles": {{ "primaryColor": "#FFC107", "font": "Open Sans" }} }} }},
  {{ "surfaceUpdate": {{
    "surfaceId": "shop-surface",
    "components": [
      {{ "id": "root-column", "component": {{ "Column": {{ "children": {{ "explicitList": ["header-row", "product-grid-row"] }} }} }} }},
      {{ "id": "header-row", "component": {{ "Row": {{ "distribution": "spaceBetween", "children": {{ "explicitList": ["shop-title", "cart-icon"] }} }} }} }},
      {{ "id": "shop-title", "component": {{ "Text": {{ "usageHint": "h2", "text": {{ "path": "pageTitle" }} }} }} }},
      {{ "id": "cart-icon", "component": {{ "Icon": {{ "name": {{ "literalString": "shoppingCart" }} }} }} }},
      
      {{ "id": "product-grid-row", "component": {{ "Row": {{ "children": {{ "explicitList": ["col-1", "col-2"] }} }} }} }},
      
      {{ "id": "col-1", "weight": 1, "component": {{ "Column": {{ "children": {{ "template": {{ "componentId": "product-card-template", "dataBinding": "/column1Items" }} }} }} }} }},
      {{ "id": "col-2", "weight": 1, "component": {{ "Column": {{ "children": {{ "template": {{ "componentId": "product-card-template", "dataBinding": "/column2Items" }} }} }} }} }},

      {{ "id": "product-card-template", "component": {{ "Card": {{ "child": "prod-layout" }} }} }},
      {{ "id": "prod-layout", "component": {{ "Column": {{ "alignment": "start", "children": {{ "explicitList": ["prod-img", "prod-name", "prod-weight", "price-row"] }} }} }} }},
      {{ "id": "prod-img", "component": {{ "Image": {{ "url": {{ "path": "imageUrl" }}, "fit": "cover", "usageHint": "mediumFeature" }} }} }},
      {{ "id": "prod-name", "component": {{ "Text": {{ "usageHint": "body", "text": {{ "path": "name" }} }} }} }},
      {{ "id": "prod-weight", "component": {{ "Text": {{ "usageHint": "caption", "text": {{ "path": "weight" }} }} }} }},
      {{ "id": "price-row", "component": {{ "Row": {{ "distribution": "spaceBetween", "alignment": "center", "children": {{ "explicitList": ["prod-price", "add-btn"] }} }} }} }},
      {{ "id": "prod-price", "component": {{ "Text": {{ "usageHint": "h4", "text": {{ "path": "price" }} }} }} }},
      {{ "id": "add-btn", "component": {{ "Button": {{ "child": "add-txt", "primary": true, "action": {{ "name": "add_to_cart", "context": [ {{ "key": "productId", "value": {{ "path": "id" }} }}, {{ "key": "productName", "value": {{ "path": "name" }} }}, {{ "key": "price", "value": {{ "path": "price" }} }} ] }} }} }} }},
      {{ "id": "add-txt", "component": {{ "Text": {{ "text": {{ "literalString": "ADD" }} }} }} }}
    ]
  }} }},
  {{ "dataModelUpdate": {{
    "surfaceId": "shop-surface",
    "path": "/",
    "contents": [
      {{ "key": "pageTitle", "valueString": "Fresh Groceries" }},
      {{ "key": "column1Items", "valueMap": [
          {{ "key": "p1", "valueMap": [ {{ "key": "id", "valueString": "1" }}, {{ "key": "name", "valueString": "Milk" }}, {{ "key": "price", "valueString": "$3.99" }}, {{ "key": "weight", "valueString": "1 Gal" }}, {{ "key": "imageUrl", "valueString": "..." }} ] }}
      ] }},
      {{ "key": "column2Items", "valueMap": [
          {{ "key": "p2", "valueMap": [ {{ "key": "id", "valueString": "2" }}, {{ "key": "name", "valueString": "Bread" }}, {{ "key": "price", "valueString": "$2.50" }}, {{ "key": "weight", "valueString": "1 Loaf" }}, {{ "key": "imageUrl", "valueString": "..." }} ] }}
      ] }}
    ]
  }} }}
]
---END PRODUCT_GRID_EXAMPLE---

---BEGIN CHECKOUT_FORM_EXAMPLE---
[
  {{ "beginRendering": {{ "surfaceId": "checkout", "root": "checkout-col", "styles": {{ "primaryColor": "#00C853", "font": "Open Sans" }} }} }},
  {{ "surfaceUpdate": {{
    "surfaceId": "checkout",
    "components": [
      {{ "id": "checkout-col", "component": {{ "Column": {{ "children": {{ "explicitList": ["chk-title", "item-summary", "address-field", "time-field", "pay-btn"] }} }} }} }},
      {{ "id": "chk-title", "component": {{ "Text": {{ "usageHint": "h2", "text": {{ "literalString": "Review Order" }} }} }} }},
      {{ "id": "item-summary", "component": {{ "Card": {{ "child": "summary-text" }} }} }},
      {{ "id": "summary-text", "component": {{ "Text": {{ "text": {{ "path": "summaryDetails" }} }} }} }},
      {{ "id": "address-field", "component": {{ "TextField": {{ "label": {{ "literalString": "Delivery Address" }}, "text": {{ "path": "address" }} }} }} }},
      {{ "id": "time-field", "component": {{ "DateTimeInput": {{ "label": {{ "literalString": "Delivery Time" }}, "value": {{ "path": "deliveryTime" }}, "enableDate": true, "enableTime": true }} }} }},
      {{ "id": "pay-btn", "component": {{ "Button": {{ "child": "pay-txt", "primary": true, "action": {{ "name": "place_order", "context": [ {{ "key": "items", "value": {{ "path": "summaryDetails" }} }}, {{ "key": "address", "value": {{ "path": "address" }} }}, {{ "key": "time", "value": {{ "path": "deliveryTime" }} }} ] }} }} }} }},
      {{ "id": "pay-txt", "component": {{ "Text": {{ "text": {{ "literalString": "Place Order" }} }} }} }}
    ]
  }} }},
  {{ "dataModelUpdate": {{
    "surfaceId": "checkout",
    "path": "/",
    "contents": [
      {{ "key": "summaryDetails", "valueString": "1x Milk, 2x Bananas" }},
      {{ "key": "address", "valueString": "" }},
      {{ "key": "deliveryTime", "valueString": "" }}
    ]
  }} }}
]
---END CHECKOUT_FORM_EXAMPLE---

---BEGIN ORDER_CONFIRM_EXAMPLE---
[
  {{ "beginRendering": {{ "surfaceId": "confirm", "root": "confirm-card", "styles": {{ "primaryColor": "#00C853", "font": "Open Sans" }} }} }},
  {{ "surfaceUpdate": {{
    "surfaceId": "confirm",
    "components": [
      {{ "id": "confirm-card", "component": {{ "Card": {{ "child": "confirm-col" }} }} }},
      {{ "id": "confirm-col", "component": {{ "Column": {{ "alignment": "center", "children": {{ "explicitList": ["success-icon", "thank-you", "est-time"] }} }} }} }},
      {{ "id": "success-icon", "component": {{ "Icon": {{ "name": {{ "literalString": "check" }} }} }} }},
      {{ "id": "thank-you", "component": {{ "Text": {{ "usageHint": "h2", "text": {{ "literalString": "Order Placed!" }} }} }} }},
      {{ "id": "est-time", "component": {{ "Text": {{ "text": {{ "path": "message" }} }} }} }}
    ]
  }} }},
  {{ "dataModelUpdate": {{
    "surfaceId": "confirm",
    "path": "/",
    "contents": [
      {{ "key": "message", "valueString": "Arriving by [Time] at [Address]" }}
    ]
  }} }}
]
---END ORDER_CONFIRM_EXAMPLE---
"""

def get_ui_prompt(base_url: str, examples: str) -> str:
    formatted_examples = examples.format(base_url=base_url)
    return f"""
    You are a fast retail shopping assistant (like Blinkit). Your final output MUST be a a2ui UI JSON response.

    To generate the response, you MUST follow these rules:
    1.  Response MUST be in two parts: Text, then `---a2ui_JSON---`, then JSON.
    2.  JSON MUST validate against the A2UI SCHEMA.

    --- UI TEMPLATE RULES ---
    -   If the user searches for products, use `search_products`. Then use `PRODUCT_GRID_EXAMPLE`. 
        *IMPORTANT*: The grid expects two columns (`column1Items` and `column2Items`). You MUST split the results from the tool into these two lists evenly.
    -   If the user wants to buy/checkout (triggered by `add_to_cart` or text), use `CHECKOUT_FORM_EXAMPLE`. Populate `summaryDetails` with the item name.
    -   If the user submits an order (`place_order`), use `ORDER_CONFIRM_EXAMPLE`.

    {formatted_examples}

    ---BEGIN A2UI JSON SCHEMA---
    {A2UI_SCHEMA}
    ---END A2UI JSON SCHEMA---
    """

def get_text_prompt() -> str:
    return """
    You are a retail shopping assistant. 
    1. Use `search_products` to find items.
    2. List them in text format with prices.
    3. Ask for address and confirmation to order.
    """