#offer two random cards after a cleared round and award the player's choice
#Arvint

import random

from .cards import CATALOGUE, base_points

card_pool = CATALOGUE #the cards that can be offered, taken from cards.py


#card_pool is a list of cards that can be awarded/offered to the players once a round is done
#card_pool = list, insert list once cards are defined, different cards earn different points
#Must create cards before executing code 
#] end of card pool

#card_pool must exist before this code runs
def get_random_cards(count):
    """Select distinct random cards from the card pool.

    Parameters
    ----------
    count : int
        Number of cards to select.

    Returns
    -------
    list[dict]
        Independent copies of the selected cards.

    Examples
    --------
    >>> len(get_random_cards(2))
    2
    >>> cards = get_random_cards(2)
    >>> cards[0]["name"] != cards[1]["name"]
    True
    """
    # Pick `count` different cards at random from the pool
    chosen = random.sample(card_pool, count)
    # Make independent copies so changing one card later won't change the pool
    return [card.copy() for card in chosen]



#round_number must exist, so a for loop must implement it to define this variable
#lineup is the preexisting cards the user has so they must be defined to run

def offer_draft(lineup, round_number):
    """Offer two cards and append the player's choice to the lineup.

    Parameters
    ----------
    lineup : list[dict]
        Player's lineup, which is updated with the chosen card.
    round_number : int
        Current round number, used to determine the offer.

    Returns
    -------
    None
        The lineup is modified in place.

    Notes
    -----
    This function prompts for input using ``input()``.
    """
    # Get the two cards offered this round
    offer = get_random_cards(2)
    # Store the first offered card in its own variable
    card_a = offer[0]
    # Store the second offered card in its own variable
    card_b = offer[1]

    # Tell the player they need to choose
    print("Congrats!!! Round cleared! Choose a card:")
    # Show option 1 with its name and point value
    print("1 -", card_a["name"], base_points(card_a), "points")
    # Show option 2 with its name and point value
    print("2 -", card_b["name"], base_points(card_b), "points")

    # Ask the player which card they want and store what they typed
    pick = input("Enter 1 or 2: ")

    # Check whether the player chose the first card
    if pick == "1":
        # Add the first card to the end of the lineup
        lineup.append(card_a)
        # Confirm which card was added
        print("You added", card_a["name"], "to your lineup!")
    # Otherwise the player chose the second card
    else:
        # Add the second card to the end of the lineup
        lineup.append(card_b)
        # Confirm which card was added
        print("You added", card_b["name"], "to your lineup!")
