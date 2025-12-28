"""MCP tool registry for Z.AI agent operations."""
from typing import Dict, Any, List

# MCP tool definitions for todo operations
MCP_TOOLS = {
    "create_todo": {
        "type": "function",
        "function": {
            "name": "create_todo",
            "description": "Create a new todo item for the user",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {
                        "type": "string",
                        "description": "Title of the todo item"
                    },
                    "description": {
                        "type": "string",
                        "description": "Detailed description of the todo"
                    },
                    "priority": {
                        "type": "string",
                        "enum": ["low", "medium", "high"],
                        "description": "Priority level of the todo"
                    },
                    "due_date": {
                        "type": "string",
                        "format": "date-time",
                        "description": "Due date for the todo (ISO 8601 format)"
                    },
                    "tags": {
                        "type": "array",
                        "items": {
                            "type": "string"
                        },
                        "description": "Tags or labels for the todo"
                    }
                },
                "required": ["title"]
            }
        }
    },
    "list_todos": {
        "type": "function",
        "function": {
            "name": "list_todos",
            "description": "List all todos with optional filters",
            "parameters": {
                "type": "object",
                "properties": {
                    "status": {
                        "type": "string",
                        "enum": ["pending", "in_progress", "completed"],
                        "description": "Filter by todo status"
                    },
                    "priority": {
                        "type": "string",
                        "enum": ["low", "medium", "high"],
                        "description": "Filter by priority level"
                    },
                    "tags": {
                        "type": "array",
                        "items": {
                            "type": "string"
                        },
                        "description": "Filter by tags"
                    },
                    "search": {
                        "type": "string",
                        "description": "Search in todo title and description"
                    },
                    "due_date_from": {
                        "type": "string",
                        "format": "date-time",
                        "description": "Filter todos due on or after this date"
                    },
                    "due_date_to": {
                        "type": "string",
                        "format": "date-time",
                        "description": "Filter todos due before this date"
                    }
                }
            }
        }
    },
    "update_todo": {
        "type": "function",
        "function": {
            "name": "update_todo",
            "description": "Update an existing todo item",
            "parameters": {
                "type": "object",
                "properties": {
                    "todo_id": {
                        "type": "string",
                        "description": "ID of the todo to update"
                    },
                    "title": {
                        "type": "string",
                        "description": "New title for the todo"
                    },
                    "description": {
                        "type": "string",
                        "description": "New description for the todo"
                    },
                    "status": {
                        "type": "string",
                        "enum": ["pending", "in_progress", "completed"],
                        "description": "New status for the todo"
                    },
                    "priority": {
                        "type": "string",
                        "enum": ["low", "medium", "high"],
                        "description": "New priority level"
                    },
                    "due_date": {
                        "type": "string",
                        "format": "date-time",
                        "description": "New due date"
                    },
                    "tags": {
                        "type": "array",
                        "items": {
                            "type": "string"
                        },
                        "description": "New tags for the todo"
                    }
                },
                "required": ["todo_id"]
            }
        }
    },
    "delete_todo": {
        "type": "function",
        "function": {
            "name": "delete_todo",
            "description": "Delete a todo item",
            "parameters": {
                "type": "object",
                "properties": {
                    "todo_id": {
                        "type": "string",
                        "description": "ID of the todo to delete"
                    }
                },
                "required": ["todo_id"]
            }
        }
    },
    "get_user_stats": {
        "type": "function",
        "function": {
            "name": "get_user_stats",
            "description": "Get user's todo statistics",
            "parameters": {
                "type": "object",
                "properties": {}
            }
        }
    },
    "search_todos": {
        "type": "function",
        "function": {
            "name": "search_todos",
            "description": "Search todos by content in title and description",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search query string"
                    }
                },
                "required": ["query"]
            }
        }
    }
}


def get_mcp_tools() -> List[Dict[str, Any]]:
    """
    Get all MCP tool definitions for Z.AI to call.
    
    Returns:
        List of tool definitions in Z.AI format
    """
    return list(MCP_TOOLS.values())


def format_tool_result(tool_name: str, result: Any, success: bool = True) -> Dict[str, Any]:
    """
    Format tool execution result for Z.AI response.
    
    Args:
        tool_name: Name of the tool that was executed
        result: Result from tool execution
        success: Whether the tool executed successfully
        
    Returns:
        Formatted result dictionary for Z.AI
    """
    if success:
        return {
            "tool_name": tool_name,
            "status": "success",
            "result": result,
            "message": f"Successfully {tool_name}"
        }
    else:
        return {
            "tool_name": tool_name,
            "status": "failed",
            "error": str(result) if result else "Unknown error",
            "message": f"Failed to {tool_name}"
        }
