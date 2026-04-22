import os
import pathlib

def list_files(directory="."):
    """Lists all files in the given directory. Default is current directory."""
    return [str(p) for p in pathlib.Path(directory).rglob('*') if p.is_file()]

def read_file(path):
    """Reads content of a file"""
    with open(path, 'r') as file:
        return file.read()

def write_file(path, content):
    """Writes content to a file"""
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(path, 'w') as file:
        file.write(content)
    return f"Successfully wrote to {path}"

def search_code(query, extension=".py", directory="."):
    """Searches for a string pattern in files within the directory."""
    results = []
    for root, _, files in os.walk(directory):
        for file in files:
            if file.endswith(extension):
                full_path = os.path.join(root, file)
                with open(full_path, 'r', errors='ignore') as f:
                    for i, line in enumerate(f, 1):
                        if query.lower() in line.lower():
                            results.append(f"{full_path}:{i}: {line.strip()}")

    return "\n".join(results) if results else "No matches found."

def edit_file(path, search_text, replace_text):
    """Replaces a specific block of text in a file."""
    content = read_file(path)
    if search_text not in content:
        return "Error: search_text not found in file. Edit failed."

    new_content = content.replace(search_text, replace_text)
    write_file(path, new_content)
    return f"Successfully edited {path}."

def execute_tool(name, args):
    """Dispatcher to run the correct tool function."""
    tools = {
        "list_files": list_files,
        "read_file": read_file,
        "write_file": write_file,
        "search_code": search_code,
        "edit_file": edit_file
    }
    if name in tools:
        try:
            return tools[name](**args)
        except Exception as e:
            return f"Error executing {name}: {str(e)}"
    return f"Error: Tool {name} not found."

TOOL_SCHEMAS = [
    {
        "name": "list_files",
        "description": "List files in the current directory",
        "parameters": {
            "type": "object",
            "properties": {
                "directory": {"type": "string", "default": "."}
            }
        }
    },
    {
        "name": "read_file",
        "description": "Read the contents of a file",
        "parameters": {
            "type": "object",
            "properties": {"path": {"type": "string"}},
            "required": ["path"]
        }
    },
    {
        "name": "write_file",
        "description": "Write content to a file",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string"},
                "content": {"type": "string"}
            },
            "required": ["path", "content"]
        }
    },
    {
        "name": "search_code",
        "description": "Search for a string pattern across the codebase",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "The string or pattern to find"},
                "extension": {"type": "string", "default": ".py"},
                "directory": {"type": "string", "default": "."}
            },
            "required": ["query"]
        }
    },
    {
        "name": "edit_file",
        "description": "Replace a specific block of text with new code",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string"},
                "search_text": {"type": "string", "description": "The exact block to replace"},
                "replace_text": {"type": "string", "description": "The new code content"}
            },
            "required": ["path", "search_text", "replace_text"]
        }
    }
]
