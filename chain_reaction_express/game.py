#core game logic for Chain Reaction Express
#bo

import pygame

from .cards import STARTER_CARDS
from .rounds import get_bonus_tokens, get_round_info, is_cleared
from .screens import choose
from .shop import visit_shop
from .run_state import create_run, update_score, clear_round
from .run_state import update_shop, next_round, get_summary
from .scoring import resolve_lineup
from .merging import merge_all
from .drafting import get_random_cards

FINAL_ROUND = 6 #max number of rounds in the game


def score_details(steps):
    """Create a readable score breakdown for each card.

    Parameters
    ----------
    steps : list[tuple[str, int, str]]
        Scoring steps containing each card's name, points, and synergy link.

    Returns
    -------
    list[str]
        Text descriptions of the score breakdown for each card.
    """
    details = [] #initialize the list to store detailed score breakdown for each card
    for name, points, link in steps: #for each entry in the scoring steps, create a detailed breakdown
        text = f"Scores {points}" #label the score for this card
        if link: #if link exists (synergy exists)
            text += "  /  synergy active" #display the synergy status for this card
        details.append(text) #add all the detailed information for this card to the list
    return details #return the list containing detailed score breakdown for each card


def prepare_round(window, fonts, lineup, info, tokens):
    """Show the pre-round screen with the predicted score and lineup.

    Parameters
    ----------
    window : pygame.Surface
        Game window.
    fonts : tuple
        Fonts used in the game.
    lineup : list[dict]
        Current lineup of cards.
    info : dict
        Information about the current round.
    tokens : int
        Number of Tokens the player has.

    Returns
    -------
    tuple[int, list[tuple[str, int, str]]]
        The predicted score and scoring steps for the round.
    """
    selected = 0 #initialize the selected card index
    message = "Select a card to move or merge it." #static message displayed to the player
    while True: #continuously show the pre-round screen until the player starts the round
        score, steps = resolve_lineup(lineup) #calculate the predicted score and scoring steps for that specific lineup, subject to changes made by the player
        title = f"Round {info['round']} of {FINAL_ROUND}    /    Preview {score}" #display round number out of number of totaal rounds, plus the predicted score calculated with resolve_lineup()
        subtitle = (f"Target {info['target']}     Bonus thresholds {info['bonus1']} and {info['bonus2']}" 
                    f"     Modifier: {info['modifier']}     Tokens: {tokens}") #display target score, bonus target thresholds, the modifier, and number of tokens the player has
        action = choose(window, fonts, title, subtitle, ["Start round", "Move left", "Move right", "Merge"], 
                        lineup, selected, score_details(steps), message=message) #display the available buttons and handle user interaction
        if action == "Start round": # if the user pressed start 
            return score, steps #finalize the score and steps for this round
        if isinstance(action, int): #checks if action is an int, indicating a card selection
            selected = action #set the selected card index to the one chosen by the player
            message = "Select a card to move or merge it." #reset the message to the default prompt
        elif action == "Merge": #if the user pressed merge
            count_before = len(lineup) #number of cards before merging
            merge_all(lineup) #merge every matching pair (same name, same tier, below three stars) using merging.py
            selected = 0 #merging changes card positions, so go back to the first card
            if len(lineup) < count_before: #if the lineup got smaller, at least one merge happened
                message = "Merged matching cards."
            else:
                message = "Merge needs another matching card of the same tier, below three stars." #static instructions
        else: #any other action, specifically moving cards left or right
            target = selected - 1 #default target for moving left
            if action == "Move right": #if user wants to move right
                target = selected + 1 #update the target for moving right
            if 0 <= target < len(lineup): #if the target index is within the valid range of the lineup
                card = lineup.pop(selected) #remove the card from current position
                lineup.insert(target, card) #insert the card at the target position
                selected = target #update the selected card index to the new position
                message = "Lineup updated." #update the message to reflect the lineup change
            else: #if the target index is out of range, tell the user
                message = "This card is already at the end in that direction."


def draft_card(window, fonts, lineup):
    """Let the player draft one of two randomly selected cards.

    Parameters
    ----------
    window : pygame.Surface
        Game window.
    fonts : tuple
        Fonts used in the game.
    lineup : list[dict]
        Current lineup of cards. The chosen card is appended to this list.

    Returns
    -------
    str
        Name of the drafted card.
    """
    offers = get_random_cards(2) #pick 2 random cards from the catalogue using drafting.py
    choice = choose(window, fonts, "Draft a card", "Click one card to add it to your lineup.", [], offers) #display a window for the player to choose a card
    lineup.append(offers[choice].copy()) #add the chosen card to the player's lineup
    return offers[choice]["name"] #return the name of the drafted card


def play_run(window, fonts):
    """Play a run of the game, including rounds, drafting, and shop visits.

    Parameters
    ----------
    window : pygame.Surface
        Game window.
    fonts : tuple
        Fonts used in the game.

    Returns
    -------
    str
        The player's selection from the run summary screen.
    """
    state = create_run() #set up the starter lineup, tokens, and run statistics using run_state.py
    lineup = state["lineup"] #the player's lineup of cards
    for number in range(1, FINAL_ROUND + 1): #for the number of rounds in the run
        info = get_round_info(number) #determine the final target, both bonus thresholds, and the modifier name for the round
        score, steps = prepare_round(window, fonts, lineup, info, state["tokens"]) #play the round and get the score and steps taken
        update_score(state, score, steps) #update the peak score and record new synergies using run_state.py
        passed = is_cleared(score, info["target"]) #determine if the round was cleared based on the user's score and the target
        bonus = 0 #initialize the bonus tokens for the round to zero
        title = "Target missed" #default title if the round is not cleared
        button = "Run summary" #default button if the round is not cleared (game over)
        if passed: #if the round was cleared
            bonus = get_bonus_tokens(score, info["target"]) #calculate bonus tokens for the round
            clear_round(state, bonus) #count the cleared round and add the bonus tokens using run_state.py
            title = "Round cleared" #change title to indicate the round was cleared
            if number < FINAL_ROUND: #allow the player to draft a card if the round is cleared and it's not the final round
                button = "Draft a card"
        subtitle = f"Score {score}    Target {info['target']}    Bonus Tokens +{bonus}    Balance {state['tokens']}" #display the round's score, target, bonus tokens earned, and current token balance
        choose(window, fonts, title, subtitle, [button], lineup,
               details=score_details(steps), clickable_cards=False) #show the score breakdown for the round without allowing card interactions
        if not passed or number == FINAL_ROUND: #if the round was not cleared or it's the final round, end the run
            break
        drafted = draft_card(window, fonts, lineup) #let the player draft a card for the next round
        if number % 3 == 0: #if the round number is a multiple of 3, visit the shop
            tokens, sales = visit_shop(window, fonts, lineup, state["tokens"], drafted) #visit the shop and update tokens and sales
            update_shop(state, tokens, sales) #save the new token balance and add sales to total earned tokens using run_state.py
        next_round(state) #move to the next round using run_state.py

    title, stats, links = get_summary(state) #end of the run (victory if all rounds cleared), build the final summary using run_state.py
    return choose(window, fonts, title, stats, ["New run", "Main menu"],
                  lines=["Synergies triggered"] + links) #display stats of the run and let the player choose to start a new run or return to the main menu


def main():
    pygame.display.init()
    pygame.font.init()
    try:
        window = pygame.display.set_mode((950, 605))
        pygame.display.set_caption("Chain Reaction Express")
        fonts = (pygame.font.Font(None, 22), pygame.font.Font(None, 28), pygame.font.Font(None, 38))
        while True:
            choice = choose(window, fonts, "Chain Reaction Express", "Build a lineup that meets each round's target.",
                            ["Start run", "How to play", "Quit"], STARTER_CARDS,
                            details=score_details(resolve_lineup(STARTER_CARDS)[1]),
                            message="Starter lineup", clickable_cards=False)
            if choice == "Quit":
                return
            if choice == "How to play":
                choose(window, fonts, "How to play", "Clear six rounds to win.", ["Main menu"], lines=[
                    "Cards score from left to right. Check the preview before starting a round.",
                    "Select a card and move it left or right to activate its neighbor bonus.",
                    "Merge two identical cards of the same tier to gain a star, up to three.",
                    "Each star adds another copy of the base points. A Catalyst's boost also grows.",
                    "Meet the target to clear. Each bonus threshold earns one Token.",
                    "Draft one card after each non-final clear. Visit the shop after round three.",
                ])
            else:
                result = play_run(window, fonts)
                while result == "New run":
                    result = play_run(window, fonts)
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
