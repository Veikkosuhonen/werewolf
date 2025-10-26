from rich.table import Table

from game_state import GameState
from console import console

def display_players(state: GameState) -> None:
    """Display all players in a formatted table."""
    table = Table(title="Players")
    
    table.add_column("Name", style="magenta")
    table.add_column("Role", style="yellow")
    table.add_column("Team", style="red")

    for player in state.players:
        row = [player.name]

        row.append(player.role.name if player.role else "None")
        row.append(player.role.team.name if player.role else "None")

        table.add_row(*row)
    
    console.print(table)

def display_center_cards(state: GameState) -> None:
    """Display the center cards."""
    table = Table(title="Center Cards")
        
    table.add_column("Role", style="yellow")
    table.add_column("Team", style="red")
    
    for card in state.center_cards:
        row = [card.name, card.team.name]
        table.add_row(*row)

    console.print(table)

def display_player_votes(state: GameState) -> None:
    """Display the votes of all players."""
    table = Table(title="Player Votes")
    
    table.add_column("Player", style="magenta")
    table.add_column("Voted For", style="cyan")

    for player in state.players:
        voted_for = player.vote if player.vote else "No Vote"
        table.add_row(player.name, voted_for)
    
    console.print(table)