import litellm
import json
import os
from rich.console import Console
from simplecoder.tools import TOOL_SCHEMAS, execute_tool
from simplecoder.permissions import PermissionManager
from simplecoder.context import ContextManager
from simplecoder.planner import Planner
from simplecoder.rag import RAGManager

console = Console()
litellm.drop_params = True

class Agent:
    def __init__(self, model, max_iterations, verbose, use_planning=False, use_rag=False, mode="manual", **kwargs):
        self.model = model
        self.max_iterations = max_iterations
        self.verbose = verbose
        self.use_planning = use_planning
        self.use_rag = use_rag

        self.permissions = PermissionManager(mode=mode)
        self.context_manager = ContextManager(keep_last_k=5)
        self.planner = Planner()
        self.history = []

        self.rag = None
        if self.use_rag:
            self.rag = RAGManager(project_id=os.getenv("GOOGLE_CLOUD_PROJECT"))
            self.rag.build_index()

    def run(self, task: str) -> str:
        if self.use_planning:
            plan = self.planner.plan(task, self.model)
            self.history.append(
                {"role": "user", "content": f"Task: {task}\nPlan: {plan}"})
        else:
            self.history.append({"role": "user", "content": task})

        if self.use_rag and self.rag:
            context_chunks = self.rag.query(task)
            rag_context = self.rag.format_context(context_chunks)
            self.history.append(
                {"role": "user", "content": f"Codebase Context:\n{rag_context}"})

        if self.use_rag:
            console.print("[bold green]Searching codebase (RAG)...[/bold green]")
            rag = RAGManager(project_id=os.getenv("GOOGLE_CLOUD_PROJECT"))
            rag.build_index() 
            context_chunks = rag.query(task)
            rag_context = rag.format_context(context_chunks)

            self.history.append({"role": "user", "content": f"Context from codebase:\n{rag_context}"})

        for i in range(self.max_iterations):
            # Context Management 
            self.history = self.context_manager.manage(
                self.history, self.model)

            # Get LLM Action
            response = litellm.completion(
                model=self.model,
                messages=self.history,
                functions=TOOL_SCHEMAS,
                function_call="auto"
            )

            message = response.choices[0].message
            self.history.append(message)

            if hasattr(message, 'function_call') and message.function_call:
                tool_name = message.function_call.name
                args = json.loads(message.function_call.arguments)

                # Permissions Check
                target = args.get('path') or args.get('query') or "system"
                if self.permissions.request_permission(tool_name, target):
                    observation = execute_tool(tool_name, args)
                else:
                    observation = "User REJECTED permission for this action."

                self.history.append({
                    "role": "function",
                    "name": tool_name,
                    "content": str(observation)
                })
            else:
                return message.content

        return "Max iterations reached."
