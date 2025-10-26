from typing import List


def select_player(actor: "Player", players: List["Player"], input: str) -> "Player":
    """Select a player based on input string."""
    valid_players = [p for p in players if p.is_alive and p != actor]
    
    name_to_player = {p.name.lower(): p for p in valid_players}
    
    input_lower = input.strip().lower()
    if input_lower in name_to_player:
        return name_to_player[input_lower]
    else:
        raise ValueError(f"Invalid player name: {input}")