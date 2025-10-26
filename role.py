from enum import Enum
from abc import ABC, abstractmethod
import random
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from game_state import GameState
    from player import Player

from action_utils import select_player

class Team(Enum):
    """Teams in the game."""
    VILLAGERS = "villagers"
    WEREWOLVES = "werewolves"
    TANNER = "tanner"


class Role(ABC):
    name = ""
    team: Team
    description = ""
    night_message = ""

    @abstractmethod
    def perform_night_action(self, actor: "Player", game_state: "GameState") -> None:
        """Perform the night action for this role."""
        pass
    
    @abstractmethod
    def has_night_action(self) -> bool:
        """Check if this role has a night action."""
        pass

    @abstractmethod    
    def get_order(self) -> int:
        """Return the order of this role during the night phase."""
        pass

    def __str__(self) -> str:
        return self.name
    
    def __repr__(self) -> str:
        return f"Role({self.name}, {self.team.value})"


class Villager(Role):
    name = "Villager"
    team = Team.VILLAGERS
    description = "Normal villagers have no special abilities and must rely on discussion and deduction to identify the werewolves. Villagers win if a werewolf gets eliminated."

    def has_night_action(self) -> bool:
        return False

    def perform_night_action(self, actor: "Player", game_state: "GameState") -> None:
        pass

    def get_order(self) -> int:
        return -1


class Werewolf(Role):
    name = "Werewolf"
    team = Team.WEREWOLVES
    description = "Werewolves are the opposing team to villagers. They are outnumbered, but know each other. They win if someone from the villagers' team gets eliminated."
    night_message = "Werewolves, wake up and look at each other!"
    
    def has_night_action(self) -> bool:
        return True

    def perform_night_action(self, actor: "Player", game_state: "GameState") -> None:
        other_werewolves = [p.name for p in game_state.players if p.role and p.role.name == "Werewolf" and p != actor]
        if other_werewolves:
            actor.send_message(f"As a werewolf, you open your eyes and see your fellow werewolf allies looking back at you. They are: {', '.join(other_werewolves)}")
        else:
            actor.send_message("As a werewolf, you open your eyes but nobody else opens their eyes. You must be the only werewolf.")
            random_card = random.choice(game_state.center_cards)
            actor.send_message(f"As the only werewolf, you get to look at a random center card: {random_card.name}.")

    def get_order(self) -> int:
        return 0


class Seer(Role):
    name = "Seer"
    team = Team.VILLAGERS
    description = "The Seer is a villager who can look at another player's role or two of the center cards during the night."
    night_message = "Seer, wake up! You may look at another player's role or two of the center cards."
    
    def has_night_action(self) -> bool:
        return True

    def perform_night_action(self, actor: "Player", game_state: "GameState") -> None:
        response = actor.prompt("As the seer, you open your eyes. You may choose to look at another player's role or two of the center cards. Type just the name of a player to view their role card or 'center' to view two center cards:")
        if (response.lower() == "center"):
            center_cards = random.sample(game_state.center_cards, 2)
            actor.send_message(f"You look at the center cards and see: {center_cards[0].name} and {center_cards[1].name}.")
        else:
            try:
                target_player = select_player(actor, game_state.players, response)
                actor.send_message(f"You look at {target_player.name}'s role card and see: {target_player.role.name}.")
            except ValueError:
                actor.send_message("No such player exists.")

    def get_order(self) -> int:
        return 1

class Robber(Role):
    name = "Robber"
    team = Team.VILLAGERS
    description = "The Robber is a villager who can swap their card with another player's card during the night and then view their new card."
    night_message = "Robber, wake up! You may swap your card with another player's card."
    
    def has_night_action(self) -> bool:
        return True

    def perform_night_action(self, actor: "Player", game_state: "GameState") -> None:
        response = actor.prompt("As the robber, you open your eyes. Decide which player to swap cards with. Type just the name of a player to swap cards with them:")
        try:
            target_player = select_player(actor, game_state.players, response)
            actor.send_message(f"You have swapped cards with {target_player.name}. {target_player.name} was a {target_player.role.name}, so you are now a {target_player.role.name}, and {target_player.name} is now a {actor.role.name}.")
            actor.role, target_player.role = target_player.role, actor.role
        except ValueError:
            actor.send_message("No such player exists.")

    def get_order(self) -> int:
        return 2
    
class Troublemaker(Role):
    name = "Troublemaker"
    team = Team.VILLAGERS
    description = "The Troublemaker is a villager who can swap the cards of two other players during the night without looking at them."
    night_message = "Troublemaker, wake up! You may swap the cards of two other players."
    
    def has_night_action(self) -> bool:
        return True

    def perform_night_action(self, actor: "Player", game_state: "GameState") -> None:
        response = actor.prompt("As the Troublemaker, you open your eyes. Decide which two players to swap. Type just the names of the players to swap cards (separated by 'and'):")

        try:
            player1_name, player2_name = response.split(" and ")
            player1 = select_player(actor, game_state.players, player1_name)
            player2 = select_player(actor, game_state.players, player2_name)
            if player1 == player2:
                actor.send_message("You cannot swap a player with themselves.")
                return
            player1.role, player2.role = player2.role, player1.role
            actor.send_message(f"You have swapped the cards of {player1.name} and {player2.name}.")
        except ValueError:
            actor.send_message("One or both of the specified players do not exist.")

    def get_order(self) -> int:
        return 3

class Insomniac(Role):
    name = "Insomniac"
    team = Team.VILLAGERS
    description = "The Insomniac is a villager who gets to look at their own card at the end of the night."
    night_message = "Insomniac, wake up! You may look at your own card."
    
    def has_night_action(self) -> bool:
        return True

    def perform_night_action(self, actor: "Player", game_state: "GameState") -> None:
        actor.send_message(f"As the Insomniac, you look at your own card and see: {actor.role.name}.")

    def get_order(self) -> int:
        return 4

class Tanner(Role):
    name = "Tanner"
    team = Team.TANNER
    description = "The Tanner is a lone role that wants to get eliminated. If the Tanner is eliminated, they win alone and everyone else loses. In all other cases, the Tanner loses."
    
    def has_night_action(self) -> bool:
        return False

    def perform_night_action(self, actor: "Player", game_state: "GameState") -> None:
        pass

    def get_order(self) -> int:
        return 0

roles = [
    Villager,
    Werewolf,
    Seer,
    Robber,
    Troublemaker,
    Insomniac,
    Tanner,
]
