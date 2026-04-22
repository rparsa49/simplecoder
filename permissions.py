from rich.prompt import Confirm

class PermissionManager:
    def __init__(self, mode="manual"):
        """
        mode: "manual" (default) for CLI prompts, 
              "auto" for web frontends or automated runs.
        """
        self.always_allow = False
        self.mode = mode

    def request_permission(self, action, target):
        if self.mode == "auto" or self.always_allow:
            return True

        message = f"Allow agent to [bold cyan]{action}[/bold cyan] on [bold magenta]{target}[/bold magenta]?"

        try:
            granted = Confirm.ask(message, default=False)

            if granted:
                stay_granted = Confirm.ask(
                    "Always allow this action for the session?", default=False)
                if stay_granted:
                    self.always_allow = True
            return granted
        except EOFError:
            return False
