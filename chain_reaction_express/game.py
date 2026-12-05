"""Run the Pygame version with python main.py."""

import random

import pygame

from .cards import CATALOGUE, STARTER_CARDS, base_points, bonus_points
from .rounds import get_bonus_tokens, get_round_info, is_cleared
from .screens import choose
from .shop import visit_shop
from .run_state import create_run, update_score, clear_round
from .run_state import update_shop, next_round, get_summary

FINAL_ROUND = 6
BUY_PRICE = 2


def resolve(lineup):
    """Score the lineup from left to right for both preview and final results."""
    score = 0
    steps = []
    previous = None
    for card in lineup:
        points = base_points(card)
        link = ""
        if previous is not None and previous["tag"] == card["follows"]:
            points += bonus_points(card)
            link = f"{previous['name']} -> {card['name']}"
        steps.append((card["name"], points, link))
        score += points
        previous = card
    return score, steps


def score_details(steps):
    details = []
    for name, points, link in steps:
        text = f"Scores {points}"
        if link:
            text += "  /  synergy active"
        details.append(text)
    return details


def prepare_round(window, fonts, lineup, info, tokens):
    selected = 0
    message = "Select a card to move or merge it."
    while True:
        score, steps = resolve(lineup)
        title = f"Round {info['round']} of {FINAL_ROUND}    /    Preview {score}"
        subtitle = (f"Target {info['target']}     Bonus thresholds {info['bonus1']} and {info['bonus2']}"
                    f"     Modifier: {info['modifier']}     Tokens: {tokens}")
        action = choose(window, fonts, title, subtitle, ["Start round", "Move left", "Move right", "Merge"],
                        lineup, selected, score_details(steps), message=message)
        if action == "Start round":
            return score, steps
        if isinstance(action, int):
            selected = action
            message = "Select a card to move or merge it."
        elif action == "Merge":
            card = lineup[selected]
            message = "Merge needs another matching card of the same tier, below three stars."
            if card["stars"] < 3:
                for index in range(len(lineup)):
                    if index != selected and card == lineup[index]:
                        first = min(index, selected)
                        second = max(index, selected)
                        lineup[first]["stars"] += 1
                        lineup.pop(second)
                        selected = first
                        message = f"Merged {card['name']} to {lineup[first]['stars']} stars."
                        break
        else:
            target = selected - 1
            if action == "Move right":
                target = selected + 1
            if 0 <= target < len(lineup):
                card = lineup.pop(selected)
                lineup.insert(target, card)
                selected = target
                message = "Lineup updated."
            else:
                message = "This card is already at the end in that direction."


def draft_card(window, fonts, lineup):
    offers = random.sample(CATALOGUE, 2)
    choice = choose(window, fonts, "Draft a card", "Click one card to add it to your lineup.", [], offers)
    lineup.append(offers[choice].copy())
    return offers[choice]["name"]


def visit_shop(window, fonts, lineup, tokens, drafted):
    stock = random.sample(CATALOGUE, 3)
    refresh_cost = 1
    sales = 0
    selling = False
    message = f"Added {drafted} to your lineup."
    while True:
        cards = stock
        switch = "Sell cards"
        subtitle = f"{tokens} Tokens     Click a card to buy it for {BUY_PRICE} Tokens."
        if selling:
            cards = lineup
            switch = "Buy cards"
            subtitle = f"{tokens} Tokens     Click an owned card to sell it for 1 Token per star."
        refresh = f"Refresh stock ({refresh_cost})"
        action = choose(window, fonts, "Token shop", subtitle, ["Next round", switch, refresh],
                        cards, message=message)
        if action == "Next round":
            return tokens, sales
        if action == switch:
            selling = not selling
        elif action == refresh:
            if tokens >= refresh_cost:
                tokens -= refresh_cost
                refresh_cost += 1
                stock = random.sample(CATALOGUE, 3)
                selling = False
                message = "Stock refreshed."
            else:
                message = "Too few Tokens to refresh."
        elif selling:
            if len(lineup) == 1:
                message = "Keep one card for the next round."
            else:
                card = lineup.pop(action)
                tokens += card["stars"]
                sales += card["stars"]
                message = f"Sold {card['name']} for {card['stars']} Token(s)."
        elif tokens >= BUY_PRICE:
            card = stock.pop(action)
            lineup.append(card.copy())
            tokens -= BUY_PRICE
            message = f"Bought {card['name']}."
        else:
            message = "Too few Tokens to buy this card."


def play_run(window, fonts):
    lineup = []
    for card in STARTER_CARDS:
        lineup.append(card.copy())
    tokens = 0
    earned = 0
    peak = 0
    cleared = 0
    links = []
    for number in range(1, FINAL_ROUND + 1):
        info = get_round_info(number)
        score, steps = prepare_round(window, fonts, lineup, info, tokens)
        peak = max(peak, score)
        for name, points, link in steps:
            if link and link not in links:
                links.append(link)
        passed = is_cleared(score, info["target"])
        bonus = 0
        title = "Target missed"
        button = "Run summary"
        if passed:
            cleared += 1
            bonus = get_bonus_tokens(score, info["target"])
            earned += bonus
            tokens += bonus
            title = "Round cleared"
            if number < FINAL_ROUND:
                button = "Draft a card"
        subtitle = f"Score {score}    Target {info['target']}    Bonus Tokens +{bonus}    Balance {tokens}"
        # The breakdown can be paged through before continuing.
        choose(window, fonts, title, subtitle, [button], lineup,
               details=score_details(steps), clickable_cards=False)
        if not passed or number == FINAL_ROUND:
            break
        drafted = draft_card(window, fonts, lineup)
        if number % 3 == 0:
            tokens, sales = visit_shop(window, fonts, lineup, tokens, drafted)
            earned += sales

    title = "All rounds cleared!" if cleared == FINAL_ROUND else "Run over"
    stats = f"Rounds cleared {cleared}/{FINAL_ROUND}     Peak score {peak}     Tokens earned {earned}"
    return choose(window, fonts, title, stats, ["New run", "Main menu"],
                  lines=["Synergies triggered"] + (links or ["None"]))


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
