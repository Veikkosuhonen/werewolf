from typing import List
from dataclasses import dataclass

from console import console
from player import Player
from role import Role


@dataclass
class GameState:
    players: List[Player]
    center_cards: List[Role]

    def broadcast_message(self, message: str, role: str = "user") -> None:
        """Send a system message to all players."""
        console.print(f"[bold yellow]All:[/bold yellow] {message}")
        for player in self.players:
            player.send_message(message, broadcasted=True, role=role)

    def broadcast_actor_message(self, actor_message: str, source: str) -> None:
        """Send an actors message to all players."""
        message = f"{source} says: [green]\"{actor_message}\"[/green]"
        ai_message = f"{source} says: \"{actor_message}\""
        console.print(f"[bold yellow]All:[/bold yellow] {message}")
        for player in self.players:
            if player.name == source:
                continue
            player.send_message(ai_message, broadcasted=True, role="user")
