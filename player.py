import re
from typing import Optional
from ai import generate_completion
from console import console
from dataclasses import dataclass
from abc import abstractmethod, ABC

@dataclass
class Message:
    content: str
    role: str

class Player(ABC):
    """Represents a player in the Werewolf game."""

    from role import Role
    def __init__(self, name: str, role: Role):
        self.name = name
        self.role = role
        self.original_role = role
        self.is_alive = True
        self.vote: Optional[str] = None

    @abstractmethod
    def send_message(self, message: str, broadcasted: bool = False, role: str = "user") -> None:
        pass

    @abstractmethod
    def prompt(self, prompt_message: str) -> str:
        pass

    def prompt_think(self, prompt_message: str) -> None:
        pass

    def look_at_card(self) -> None:
        """Inform the player of their role."""
        self.send_message(f"You look at your card: {self.role.name}.")
    
    def __str__(self) -> str:
        role_info = f" ({self.original_role.name} -> {self.role.name})" if self.original_role != self.role else f" ({self.role.name})"
        return f"{self.name}{role_info}"
    
    def __repr__(self) -> str:
        return f"Player(name={self.name}, role={self.role}, alive={self.is_alive})"

class HumanPlayer(Player):
    """Represents a human player."""
    def send_message(self, message: str, broadcasted: bool = False, role: str = "user") -> None:
        if not broadcasted:
            return console.print(f"[bold cyan]{self.name}:[/bold cyan] {message}")
    
    def prompt(self, prompt_message: str) -> str:
        from rich.prompt import Prompt
        return Prompt.ask(f"[bold cyan]{self.name}:[/bold cyan] {prompt_message}")

class AIPlayer(Player):
    memory: list[Message]
    """Represents an AI-controlled player."""
    from role import Role
    def __init__(self, name: str, role: Role):
        super().__init__(name, role)
        self.memory = []

    def send_message(self, message: str, broadcasted: bool = False, role: str = "user") -> None:
        if not broadcasted:
            console.print(f"[bold cyan]{self}:[/bold cyan] {message}")
        self.memory.append(Message(content=message, role=role))

    def prompt(self, prompt_message: str) -> str:
        console.print(f"[bold cyan]{self}:[/bold cyan] {prompt_message}")
        self.memory.append(Message(content=prompt_message, role="user"))
        
        messages = [{"role": msg.role, "content": msg.content} for msg in self.memory]

        response = generate_completion(messages)
        
        self.memory.append(Message(content=response, role="assistant"))

        # Remove <think> tags if present and everything inside them
        response = re.sub(r'<think>.*?</think>', '', response, flags=re.DOTALL)

        return response
    
    def prompt_think(self, prompt_message: str) -> None:
        console.print(f"[bold cyan]{self}:[/bold cyan] {prompt_message}")
        self.memory.append(Message(content=prompt_message, role="user"))
        
        messages = [{"role": msg.role, "content": msg.content} for msg in self.memory]

        response = generate_completion(messages)

        console.print(f"[bold cyan]{self} (thinking):[/bold cyan] [cyan]{response}[/cyan]")
        
        self.memory.append(Message(content=response, role="assistant"))

