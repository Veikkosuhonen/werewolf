from dataclasses import dataclass
from rich.prompt import IntPrompt, Prompt
from typing import List, Tuple
import random
import re

from game_state import GameState
from player import Player, HumanPlayer, AIPlayer
from role import Role, Villager, Werewolf, Seer, Robber, Troublemaker, Tanner, Insomniac, roles
from console import console
from display import display_player_votes, display_players, display_center_cards

def create_players(num_players: int, roles: List[Role]) -> List[Player]:
    """Create player objects and get their names."""
    player_names = [
        "Yami",
        "Rhimi",
        "Oly",
        "Lotai",
        "Yeremii",
        "Vecho",
    ]
    players = []
    
    for i in range(num_players):
        name = player_names[i]
        player = AIPlayer(name=name, role=roles[i])
        players.append(player)
    
    return players

def pick_roles(num_players: int, role_card_pool: List[Role]) -> Tuple[List[Role], List[Role]]:
    random.shuffle(role_card_pool)
    player_roles = role_card_pool[:num_players]
    center_cards = role_card_pool[num_players:num_players + 3]
    return (player_roles, center_cards)

def play():
    """Start a new Werewolf game."""
    num_players = 6

    # Create role card pool
    role_card_pool = [
        Villager(),
        Villager(),
        Werewolf(),
        Werewolf(),
        Insomniac(),
        Seer(),
        Robber(),
        Troublemaker(),
        Tanner(),
    ]

    (player_roles, center_cards) = pick_roles(num_players, role_card_pool)

    # Create players
    players = create_players(num_players, player_roles)

    game_state = GameState(
        players=players,
        center_cards=center_cards,
    )
    
    # Display players with roles for debugging
    display_players(game_state)

    # Display remaining cards in the center
    display_center_cards(game_state)

    console.print("\n[bold purple]--- Rules ---[/bold purple]\n")

    game_state.broadcast_message("You are about to play One Night Werewolf with some other people! Follow the instructions carefully. Sometimes you will be prompted for a specific response. Type exactly what is requested to proceed. When speaking to the group, be concise. They are people you know well so no need to be polite. Use humour when appropriate. But remember, in the end the game is a ruthless competition for victory. Do your best to win!", role="system")
    
    for player in game_state.players:
        player.send_message(f"You are playing One Night Werewolf with {num_players-1} other people! Your name is {player.name}. You are playing with: " +", ".join([p.name for p in game_state.players if p != player]))

    game_state.broadcast_message(f"In One Night Werewolf, there are two teams: Villagers and Werewolves. Everyone is dealt a role card face down that only they can see. There is a total of {len(role_card_pool)} cards, so {len(center_cards)} are left in the center. At night, some roles have special abilities they can use which give some players additional information and may also result in some players' roles and team changing! After the night phase, everyone discusses who to eliminate, and the decision is made by a vote. The eliminated player and their team loses (with some exceptions)! These are the different roles:")
    for role in roles:
        num_cards = sum(1 for c in role_card_pool if c.name == role.name)
        game_state.broadcast_message(f"{role.name} ({num_cards}): {role.description}")
    
    game_state.broadcast_message("Some rule clarifications: If you get eliminated, you lose along with your team (with the exception of the Tanner). If there is a tie in votes, the werewolves win. If your role changes during the night, you win or lose based on your final role at the end of the game. During the night phase, only your original role matters (any changed roles only take effect at the end).")
    
    console.print("\n[bold purple]--- Preparation ---[/bold purple]\n")

    game_state.broadcast_actor_message("Everyone, please look at your role cards.", source="The Moderator")

    # Each player sees their role
    for player in game_state.players:
        player.look_at_card()

    # The night begins...
    console.print("\n[bold purple]--- Night phase ---[/bold purple]\n")
    game_state.broadcast_actor_message("The night has begun. Everyone, close your eyes.", source="The Moderator")

    announced_roles = set()
    # Night actions in order
    active_players = sorted(filter(lambda p: p.role.has_night_action(), game_state.players), key=lambda p: p.role.get_order())
    for player in active_players:
        role = player.original_role
        if role.name not in announced_roles:
            game_state.broadcast_actor_message(role.night_message, source="The Moderator")
            announced_roles.add(role.name)
        role.perform_night_action(player, game_state)

    display_players(game_state)

    console.print("\n[bold purple]--- Morning ---[/bold purple]\n")

    # End of night
    game_state.broadcast_actor_message("The night has ended. Everyone, open your eyes.", source="The Moderator")

    console.print("\n[bold purple]--- Game plans ---[/bold purple]\n")

    for player in game_state.players:
        player.prompt_think("Before the discussion begins, now is a good time to briefly think of your game plan in secrecy. Make a secret game plan:")

    game_state.broadcast_actor_message("Now you must discuss among yourselves who to eliminate. You will have 3 rounds of discussion, and every time you may either say something or pass. After the discussion, everyone will vote on who to eliminate, which decides the game.", source="The Moderator")

    # 3 rounds of discussion
    for round_num in range(1, 4):
        console.print(f"\n[bold purple]--- Discussion Round {round_num} ---[/bold purple]\n")

        for player in game_state.players:
            response = player.prompt("Now it's your turn to speak to everyone. Wrap everything you want to say to other players in quotes. You can also say \"<silence>\" or any other gesture.")
            public_response = re.search(r'"(.*?)"', response)
            if public_response:
                public_response = public_response.group(1)
            else:
                public_response = response
            game_state.broadcast_actor_message(public_response, source=player.name)

    console.print("\n[bold purple]--- Voting ---[/bold purple]\n")

    game_state.broadcast_actor_message("Discussion time is over. Now, it's time to vote on who to eliminate. The voting result will determine the outcome of the game.", source="The Moderator")

    # Voting phase
    for player in game_state.players:
        # player.prompt_think("You still have a second among yourself to think in secrecy. Plan who you want to vote for:")
        vote = player.prompt("Who do you vote to be eliminated? Type just the player's name and nothing else:")
        player.vote = vote

    console.print("\n[bold purple]--- Result ---[/bold purple]\n")
    
    # Show votes
    display_player_votes(game_state)
    
    # Determine who is eliminated. In case of a tie, no one is eliminated.
    vote_counts = {}
    for player in game_state.players:
        if player.vote not in vote_counts:
            vote_counts[player.vote] = 0
        vote_counts[player.vote] += 1

    max_votes = max(vote_counts.values())
    eliminated_players = [name for name, count in vote_counts.items() if count == max_votes]

    if len(eliminated_players) == 1:
        eliminated_name = eliminated_players[0]
        eliminated_player = next((p for p in game_state.players if p.name == eliminated_name), None)
        if eliminated_player:
            eliminated_player.is_alive = False
            game_state.broadcast_message(f"{eliminated_player.name}, {eliminated_player.role.name} has been eliminated!")
    else:
        game_state.broadcast_message("There was a tie in the votes. No one is eliminated.")
