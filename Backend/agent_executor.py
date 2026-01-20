# Copyright 2025 Google LLC
# Licensed under the Apache License, Version 2.0

import json
import logging
from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.server.tasks import TaskUpdater
from a2a.types import DataPart, Part, Task, TaskState, TextPart, UnsupportedOperationError
from a2a.utils import new_agent_parts_message, new_agent_text_message, new_task
from a2a.utils.errors import ServerError
from a2ui.a2ui_extension import create_a2ui_part, try_activate_a2ui_extension

from agent import RetailAgent

logger = logging.getLogger(__name__)

class RetailAgentExecutor(AgentExecutor):
    def __init__(self, base_url: str):
        self.ui_agent = RetailAgent(base_url=base_url, use_ui=True)
        self.text_agent = RetailAgent(base_url=base_url, use_ui=False)

    async def execute(self, context: RequestContext, event_queue: EventQueue) -> None:
        query = ""
        ui_event_part = None
        action = None
        
        use_ui = try_activate_a2ui_extension(context)
        agent = self.ui_agent if use_ui else self.text_agent

        # 1. Parse Input
        if context.message and context.message.parts:
            for part in context.message.parts:
                if isinstance(part.root, DataPart) and "userAction" in part.root.data:
                    ui_event_part = part.root.data["userAction"]

        # 2. Handle UI Events (Button Clicks)
        if ui_event_part:
            action = ui_event_part.get("actionName")
            ctx = ui_event_part.get("context", {})

            if action == "add_to_cart":
                prod_name = ctx.get("productName", "Item")
                query = f"USER_WANTS_TO_BUY: {prod_name}. Show me the checkout form."
            elif action == "place_order":
                items = ctx.get("items", "")
                addr = ctx.get("address", "")
                time = ctx.get("time", "")
                query = f"User submitted order for {items} at {addr} for {time}. Show confirmation."
            else:
                query = f"Event: {action} Data: {ctx}"
        else:
            query = context.get_user_input()

        # 3. Task Management
        task = context.current_task or new_task(context.message)
        if not context.current_task:
            await event_queue.enqueue_event(task)
        
        updater = TaskUpdater(event_queue, task.id, task.context_id)

        # 4. Stream Response
        async for item in agent.stream(query, task.context_id):
            if not item["is_task_complete"]:
                await updater.update_status(TaskState.working, new_agent_text_message(item["updates"], task.context_id, task.id))
                continue

            # 5. Parse Final Output (Text vs JSON)
            content = item["content"]
            final_parts = []
            
            if "---a2ui_JSON---" in content:
                txt, json_str = content.split("---a2ui_JSON---", 1)
                if txt.strip(): 
                    final_parts.append(Part(root=TextPart(text=txt.strip())))
                
                try:
                    clean_json = json_str.strip().lstrip("```json").rstrip("```").strip()
                    data = json.loads(clean_json)
                    if isinstance(data, list):
                        for m in data: final_parts.append(create_a2ui_part(m))
                    else:
                        final_parts.append(create_a2ui_part(data))
                except Exception as e:
                    logger.error(f"JSON Error: {e}")
            else:
                final_parts.append(Part(root=TextPart(text=content.strip())))

            # 6. Send
            final_state = TaskState.completed if action == "place_order" else TaskState.input_required
            await updater.update_status(final_state, new_agent_parts_message(final_parts, task.context_id, task.id), final=(final_state == TaskState.completed))
            break
            
    async def cancel(self, request, event_queue):
        raise ServerError(error=UnsupportedOperationError())