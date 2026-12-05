
# Track the current round, lineup, tokens and run statistics
# Subhadra Ghimire (SG)

from .cards import STARTER_CARDS

FINAL_ROUND = 6

# Set up the values at the start of a new game
def create_run():
    lineup = []

    for card in STARTER_CARDS:
        lineup.append(card.copy())

    state = {
        "round": 1,
        "lineup": lineup,
        "tokens": 0,
        "earned": 0,
        "peak": 0,
        "cleared": 0,
        "links": []
    }

    return state

# Update the highest score and record new synergies
def update_score(state, score, steps):
    if score > state["peak"]:
        state["peak"] = score

    for name, points, link in steps:
        if link != "" and link not in state["links"]:
            state["links"].append(link)

# Update the stats when a round is cleared
def clear_round(state, bonus):
    state["cleared"] = state["cleared"] + 1
    state["tokens"] = state["tokens"] + bonus
    state["earned"] = state["earned"] + bonus

# Update tokens after visiting the shop
def update_shop(state, tokens, sales):
    state["tokens"] = tokens
    state["earned"] = state["earned"] + sales

# Move to the next round
def next_round(state):
    state["round"] = state["round"] + 1

# Create the statistics shown at the end of the game
def get_summary(state):
    if state["cleared"] == FINAL_ROUND:
        title = "All rounds cleared!"
    else:
        title = "Run over"

    stats = f"Rounds cleared {state['cleared']}/{FINAL_ROUND}"
    stats = stats + f"     Peak score {state['peak']}"
    stats = stats + f"     Tokens earned {state['earned']}"

    links = state["links"]

    if len(links) == 0:
        links = ["None"]

    return title, stats, links
