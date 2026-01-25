"""Chat agent configuration - Simple rule-based chatbot."""
from typing import List, Dict, Any
import re
import logging
from sqlmodel import Session
from src.database.connection import get_session
from src.mcp.tools.add_task import add_task
from src.mcp.tools.list_tasks import list_tasks
from src.mcp.tools.complete_task import complete_task
from src.mcp.tools.update_task import update_task
from src.mcp.tools.delete_task import delete_task

logger = logging.getLogger(__name__)


def create_chat_agent(tools: List[Dict[str, Any]]):
    """
    Create a simple rule-based chat agent.

    Args:
        tools: List of MCP tool definitions (not used in rule-based version)

    Returns:
        Configured agent
    """
    logger.info(f"Simple rule-based chat agent created")
    return {
        "type": "rule-based",
        "tools": tools
    }


def parse_user_intent(message: str) -> Dict[str, Any]:
    """
    Parse user message to determine intent and extract parameters.

    Args:
        message: User's message

    Returns:
        Dictionary with intent and parameters
    """
    message_lower = message.lower().strip()

    # Add task patterns
    add_patterns = [
        r'add\s+(?:a\s+)?task\s+(?:to\s+)?(.+)',
        r'create\s+(?:a\s+)?task\s+(?:to\s+)?(.+)',
        r'new\s+task\s+(?:to\s+)?(.+)',
        r'i\s+need\s+to\s+(.+)',
        r'remind\s+me\s+to\s+(.+)',
    ]

    for pattern in add_patterns:
        match = re.search(pattern, message_lower)
        if match:
            return {
                "intent": "add_task",
                "title": match.group(1).strip()
            }

    # List tasks patterns
    list_patterns = [
        r'show\s+(?:me\s+)?(?:my\s+)?tasks?',
        r'list\s+(?:my\s+)?tasks?',
        r'what\s+(?:are\s+)?(?:my\s+)?tasks?',
        r'view\s+(?:my\s+)?tasks?',
        r'get\s+(?:my\s+)?tasks?',
        r'what\s+do\s+i\s+have\s+to\s+do',
        r'what\'?s\s+pending',
    ]

    for pattern in list_patterns:
        if re.search(pattern, message_lower):
            # Check if asking for completed tasks
            if 'complete' in message_lower or 'done' in message_lower or 'finished' in message_lower:
                return {"intent": "list_tasks", "filter": "completed"}
            elif 'pending' in message_lower or 'incomplete' in message_lower or 'todo' in message_lower:
                return {"intent": "list_tasks", "filter": "pending"}
            return {"intent": "list_tasks", "filter": "all"}

    # Complete task patterns
    complete_patterns = [
        r'(?:mark\s+)?(?:task\s+)?(\d+)\s+(?:as\s+)?(?:complete|done|finished)',
        r'complete\s+(?:task\s+)?(\d+)',
        r'finish\s+(?:task\s+)?(\d+)',
        r'done\s+(?:with\s+)?(?:task\s+)?(\d+)',
    ]

    for pattern in complete_patterns:
        match = re.search(pattern, message_lower)
        if match:
            return {
                "intent": "complete_task",
                "task_id": int(match.group(1))
            }

    # Delete task patterns
    delete_patterns = [
        r'delete\s+(?:task\s+)?(\d+)',
        r'remove\s+(?:task\s+)?(\d+)',
        r'cancel\s+(?:task\s+)?(\d+)',
    ]

    for pattern in delete_patterns:
        match = re.search(pattern, message_lower)
        if match:
            return {
                "intent": "delete_task",
                "task_id": int(match.group(1))
            }

    # Update task patterns
    update_patterns = [
        r'update\s+(?:task\s+)?(\d+)\s+(?:to\s+)?(.+)',
        r'change\s+(?:task\s+)?(\d+)\s+(?:to\s+)?(.+)',
        r'edit\s+(?:task\s+)?(\d+)\s+(?:to\s+)?(.+)',
    ]

    for pattern in update_patterns:
        match = re.search(pattern, message_lower)
        if match:
            return {
                "intent": "update_task",
                "task_id": int(match.group(1)),
                "new_title": match.group(2).strip()
            }

    # Help/capabilities
    help_patterns = [
        r'what\s+can\s+you\s+do',
        r'help',
        r'how\s+do\s+(?:i|you)',
        r'commands?',
    ]

    for pattern in help_patterns:
        if re.search(pattern, message_lower):
            return {"intent": "help"}

    # Default: unknown intent
    return {"intent": "unknown"}


def execute_agent(agent: Dict[str, Any], messages: List[Dict[str, str]], user_id: str) -> Dict[str, Any]:
    """
    Execute the rule-based agent.

    Args:
        agent: Agent configuration
        messages: Conversation history
        user_id: User ID for tool invocation

    Returns:
        Agent response
    """
    try:
        # Get the last user message
        user_message = messages[-1]["content"] if messages else ""

        # Parse intent
        intent_data = parse_user_intent(user_message)
        intent = intent_data.get("intent")

        # Get database session
        session = next(get_session())

        try:
            # Execute based on intent
            if intent == "add_task":
                title = intent_data.get("title", "")
                try:
                    result = add_task(session, user_id, title)
                    return {
                        "response": f"Task added successfully!\n\n{title}\n\nTask ID: {result['task']['id']}",
                        "tool_calls": []
                    }
                except Exception as e:
                    return {
                        "response": f"Failed to add task: {str(e)}",
                        "tool_calls": []
                    }

            elif intent == "list_tasks":
                filter_type = intent_data.get("filter", "all")
                try:
                    result = list_tasks(session, user_id, status=filter_type)
                    tasks = result.get("tasks", [])

                    if not tasks:
                        return {
                            "response": "You don't have any tasks yet.\n\nTry saying: Add a task to buy groceries",
                            "tool_calls": []
                        }

                    # Filter tasks
                    if filter_type == "completed":
                        header = "Completed Tasks:\n\n"
                    elif filter_type == "pending":
                        header = "Pending Tasks:\n\n"
                    else:
                        header = "Your Tasks:\n\n"

                    task_list = []
                    for task in tasks:
                        status = "[DONE]" if task.get("completed") else "[TODO]"
                        task_list.append(f"{status} Task {task['id']}: {task['title']}")

                    response = header + "\n".join(task_list)
                    response += f"\n\nTotal: {len(tasks)} task(s)"

                    return {
                        "response": response,
                        "tool_calls": []
                    }
                except Exception as e:
                    return {
                        "response": f"Failed to list tasks: {str(e)}",
                        "tool_calls": []
                    }

            elif intent == "complete_task":
                task_id = intent_data.get("task_id")
                try:
                    result = complete_task(session, user_id, task_id)
                    task = result.get("task", {})
                    return {
                        "response": f"Task completed!\n\n{task.get('title', 'Task')}\n\nGreat job!",
                        "tool_calls": []
                    }
                except Exception as e:
                    return {
                        "response": f"Failed to complete task: {str(e)}",
                        "tool_calls": []
                    }

            elif intent == "delete_task":
                task_id = intent_data.get("task_id")
                try:
                    result = delete_task(session, user_id, task_id)
                    return {
                        "response": f"Task {task_id} deleted successfully!",
                        "tool_calls": []
                    }
                except Exception as e:
                    return {
                        "response": f"Failed to delete task: {str(e)}",
                        "tool_calls": []
                    }

            elif intent == "update_task":
                task_id = intent_data.get("task_id")
                new_title = intent_data.get("new_title", "")
                try:
                    result = update_task(session, user_id, task_id, new_title)
                    return {
                        "response": f"Task {task_id} updated!\n\n{new_title}",
                        "tool_calls": []
                    }
                except Exception as e:
                    return {
                        "response": f"Failed to update task: {str(e)}",
                        "tool_calls": []
                    }

            elif intent == "help":
                return {
                    "response": """Hi! I'm your Todo Assistant!

Here's what I can do:

ADD TASKS:
- "Add a task to buy milk"
- "Create a task to call mom"
- "I need to finish homework"

VIEW TASKS:
- "Show me my tasks"
- "List all tasks"
- "What's pending?"

COMPLETE TASKS:
- "Mark task 1 as complete"
- "Complete task 2"
- "Done with task 3"

UPDATE TASKS:
- "Update task 1 to buy groceries"
- "Change task 2 to call dad"

DELETE TASKS:
- "Delete task 1"
- "Remove task 2"

Just talk naturally and I'll understand!""",
                    "tool_calls": []
                }

            else:
                return {
                    "response": """I'm not sure what you want me to do.

Try saying:
- "Add a task to buy milk"
- "Show me my tasks"
- "Help" - to see all commands

What would you like to do?""",
                    "tool_calls": []
                }

        finally:
            session.close()

    except Exception as e:
        logger.error("Error executing rule-based agent", exc_info=True)
        return {
            "response": "I'm sorry, I encountered an error. Please try again.",
            "error": str(e),
            "tool_calls": []
        }

