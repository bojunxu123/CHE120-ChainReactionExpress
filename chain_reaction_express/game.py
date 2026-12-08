#core game logic for Chain Reaction Express
#bo

import random

import pygame

from .cards import CATALOGUE, STARTER_CARDS, base_points, bonus_points
from .rounds import get_bonus_tokens, get_round_info, is_cleared
from .screens import choose
from .shop import visit_shop
from .run_state import create_run, update_score, clear_round
from .run_state import update_shop, next_round, get_summary

FINAL_ROUND = 6 #max number of rounds in the game
BUY_PRICE = 2 #cost of buying a card from the shop


def resolve(lineup):
    """Resolve the score for a given lineup of cards.

    Parameters
    ----------
    lineup : list[dict]
        Card information for the player's current lineup.

    Returns
    -------
    tuple[int, list[tuple[str, int, str]]]
        The total score and a list of scoring steps for each card.
    """
    score = 0 #score starts at 0 and accumulates as each card is evaluated
    steps = [] #list to keep track of scoring steps for each card
    previous = None #tracker for the previous card in the lineup, for synergies and such
    for card in lineup: #for each card in the lineup,
        points = base_points(card) #first start off with the card's base points. these are guaranteed
        link = "" #initialize the link for synergy tracking
        if previous is not None and previous["tag"] == card["follows"]: #if the card being evaluated comes after another card, apply the synergy bonus if applicable
            points += bonus_points(card) #add the bonus points for the synergy
            link = f"{previous['name']} -> {card['name']}" #record the synergy as a string for documentation purposes
        steps.append((card["name"], points, link)) #add the card's name, number of total evaluated points, and the synergy activated (if any) as a list
        score += points #the total score is the sum of all evaluated points
        previous = card #update the previous card tracker for the next iteration
    return score, steps #return the total score and the detailed scoring steps for each card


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
        score, steps = resolve(lineup) #calculate the predicted score and scoring steps for that specific lineup, subject to changes made by the player
        title = f"Round {info['round']} of {FINAL_ROUND}    /    Preview {score}" #display round number out of number of totaal rounds, plus the predicted score calculated with resolve()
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
            card = lineup[selected]#specify the card selected for merging
            message = "Merge needs another matching card of the same tier, below three stars." #static instructions
            if card["stars"] < 3: #only allow merging if the card has less than 3 stars
                for index in range(len(lineup)): #for the number of cards in the lineup
                    if index != selected and card == lineup[index]: #if the user selected another card of the same tier for merging
                        first = min(index, selected) #the first card to merge (lower index)
                        second = max(index, selected) #the second card to merge (higher index)
                        lineup[first]["stars"] += 1 #upgrade the first card's stars
                        lineup.pop(second) #remove the second card 
                        selected = first #update the selected card index to the first card after merging
                        message = f"Merged {card['name']} to {lineup[first]['stars']} stars." #update the message to reflect the merge result
                        break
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
    offers = random.sample(CATALOGUE, 2) #pick 2 random cards from the catalogue from the cards module
    choice = choose(window, fonts, "Draft a card", "Click one card to add it to your lineup.", [], offers) #display a window for the player to choose a card
    lineup.append(offers[choice].copy()) #add the chosen card to the player's lineup
    return offers[choice]["name"] #return the name of the drafted card


def visit_shop(window, fonts, lineup, tokens, drafted):
    """Let the player buy or sell cards in the Token shop.

    Parameters
    ----------
    window : pygame.Surface
        Game window.
    fonts : tuple
        Fonts used in the game.
    lineup : list[dict]
        Current lineup of cards. Cards bought or sold update this list.
    tokens : int
        Number of Tokens the player has.
    drafted : str
        Name of the card just drafted.

    Returns
    -------
    tuple[int, int]
        Updated Token balance and total Tokens earned from sales.
    """
    stock = random.sample(CATALOGUE, 3) #pick 3 random cards from the catalogue for the shop stock
    refresh_cost = 1 #initial cost to refresh the shop stock
    sales = 0 #sale counter to track total sales
    selling = False #flag to indicate if the player is in selling mode
    message = f"Added {drafted} to your lineup." #initial message to display in the shop window
    while True: #while in the shop window
        cards = stock #displayed cards in the shop window
        switch = "Sell cards" #button to switch to selling mode
        subtitle = f"{tokens} Tokens     Click a card to buy it for {BUY_PRICE} Tokens." #tell the player how many tokens they have and the cost to buy a card
        if selling: #if the player is in selling mode, display their lineup instead of the shop stock
            cards = lineup #the displayed cards are the player's owned cards
            switch = "Buy cards" #button to switch back to buying mode
            subtitle = f"{tokens} Tokens     Click an owned card to sell it for 1 Token per star." #tell the player how many tokens they have and the selling rate
        refresh = f"Refresh stock ({refresh_cost})" #button to refresh the shop stock
        action = choose(window, fonts, "Token shop", subtitle, ["Next round", switch, refresh],
                        cards, message=message) #display the shop window and get the player's action
        if action == "Next round": #if the user chose next round
            return tokens, sales #return the updated tokens and total sales
        if action == switch: #if the user chose to switch between buying and selling mode1
            selling = not selling #reverse the boolean flag to switch modes
        elif action == refresh: #if the user spent tokens to refresh the shop stock
            if tokens >= refresh_cost: #if the user can afford to refresh the shop stock
                tokens -= refresh_cost #subtract the cost from the user's tokens
                refresh_cost += 1 #increment the cost for the next refresh
                stock = random.sample(CATALOGUE, 3) #refresh the shop stock
                selling = False #switch back to buying mode after refreshing
                message = "Stock refreshed." #inform the user that the stock refreshed
            else:
                message = "Too few Tokens to refresh." #else if the user can't afford it then display this message
        elif selling: #if in selling mode, handle selling of owned cards
            if len(lineup) == 1: #if the user has one card
                message = "Keep one card for the next round." #don't let the user sell it
            else: #if the user has multiple cards
                card = lineup.pop(action) #remove the selected card from the user's lineup for selling
                tokens += card["stars"] #add the card's star value to the user's tokens
                sales += card["stars"] #increment the total sales by the card's star value
                message = f"Sold {card['name']} for {card['stars']} Token(s)." #inform the user of the sale
        elif tokens >= BUY_PRICE: #if tokens exceed the standard buy price for a card
            card = stock.pop(action) #remove the selected card from the shop stock
            lineup.append(card.copy()) #add a copy of the card to the user's lineup
            tokens -= BUY_PRICE #subtract the buy price from the user's tokens
            message = f"Bought {card['name']}." #inform the user of the purchase
        else: #if the user can't afford the card
            message = "Too few Tokens to buy this card." #display a message indicating insufficient tokens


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
    lineup = [] #starter lineup, empty at first
    for card in STARTER_CARDS: #for the number of cards in starter deck
        lineup.append(card.copy()) #add a copy of each starter card to the lineup
    tokens = 0 #start with zero tokens
    earned = 0 #total tokens earned during the run, initially zero
    peak = 0 #highest score achieved during the run, initially zero
    cleared = 0 #number of rounds cleared, initially zero
    links = [] #list of unique links triggered during the run
    for number in range(1, FINAL_ROUND + 1): #for the number of rounds in the run
        info = get_round_info(number) #determine the final target, both bonus thresholds, and the modifier name for the round
        score, steps = prepare_round(window, fonts, lineup, info, tokens) #play the round and get the score and steps taken
        peak = max(peak, score) #update the peak score if the current score is higher
        for name, points, link in steps: #for each argument in the steps of the round
            if link and link not in links: # if link exists and it's not already in the list of triggered links
                links.append(link) #add it to the list of triggered links
        passed = is_cleared(score, info["target"]) #determine if the round was cleared based on the user's score and the target
        bonus = 0 #initialize the bonus tokens for the round to zero
        title = "Target missed" #default title if the round is not cleared
        button = "Run summary" #default button if the round is not cleared (game over)
        if passed: #if the round was cleared
            cleared += 1 #increment number of rounds cleared
            bonus = get_bonus_tokens(score, info["target"]) #calculate bonus tokens for the round
            earned += bonus #add bonus tokens to total earned
            tokens += bonus #add bonus tokens to current balance
            title = "Round cleared" #change title to indicate the round was cleared
            if number < FINAL_ROUND: #allow the player to draft a card if the round is cleared and it's not the final round
                button = "Draft a card"
        subtitle = f"Score {score}    Target {info['target']}    Bonus Tokens +{bonus}    Balance {tokens}" #display the round's score, target, bonus tokens earned, and current token balance
        choose(window, fonts, title, subtitle, [button], lineup,
               details=score_details(steps), clickable_cards=False) #show the score breakdown for the round without allowing card interactions
        if not passed or number == FINAL_ROUND: #if the round was not cleared or it's the final round, end the run
            break
        drafted = draft_card(window, fonts, lineup) #let the player draft a card for the next round
        if number % 3 == 0: #if the round number is a multiple of 3, visit the shop
            tokens, sales = visit_shop(window, fonts, lineup, tokens, drafted) #visit the shop and update tokens and sales
            earned += sales #add sales to total earned tokens

    title = "All rounds cleared!" if cleared == FINAL_ROUND else "Run over" #end of the run (victory if all rounds cleared), display final summary
    stats = f"Rounds cleared {cleared}/{FINAL_ROUND}     Peak score {peak}     Tokens earned {earned}"
    return choose(window, fonts, title, stats, ["New run", "Main menu"],
                  lines=["Synergies triggered"] + (links or ["None"])) #display stats of the run and let the player choose to start a new run or return to the main menu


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
                            details=["Scores 3", "Scores 4  /  synergy active"],
                            message="Starter lineup", clickable_cards=False)
            if choice == "Quit":
                return
            if choice == "How to play":
                choose(window, fonts, "How to play", "Clear six rounds to win.", ["Main menu"], lines=[
                    "Cards score from left to right. Check the preview before starting a round.",
                    "Select a card and move it left or right to activate its neighbor bonus.",
                    "Merge two identical cards of the same tier to gain a star, up to three.",
                    "Each star adds another copy of the base points and the synergy bonus.",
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
