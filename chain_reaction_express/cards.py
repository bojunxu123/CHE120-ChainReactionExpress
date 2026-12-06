#card definitions and scoring rules for Chain Reaction Express
#bo


def make_card(name, tag, base, follows="", bonus=0):
    """Create a one-star card. 'follows' is the tag that triggers its bonus.

    Args:
        name: the name of the card
        tag: the tag of the card
        base: the base points of the card
        follows: the tag that triggers the bonus
        bonus: the bonus points of the card

    Returns:
        dict: a dictionary representing the card
    """
    return {
        "name": name,
        "tag": tag,
        "base": base,
        "follows": follows,
        "bonus": bonus,
        "stars": 1,
    }


STARTER_CARDS = [
    #starter cards the player starts with
    make_card("Exotherm", "Spark", 3),
    make_card("Catalyst", "Link", 1, follows="Spark", bonus=3),
]

#the whole catalogue of cards is the starter cards plus additional cards
CATALOGUE = STARTER_CARDS + [
    make_card("Polymer Chain", "Link", 2, follows="Link", bonus=2),
    make_card("Equilibrium", "Spark", 2, follows="Link", bonus=2),
]

def base_points(card):
    """calculate the base points of a card based on its stars

    Args:
        card: the card dictionary

    Returns:
        int: the base points of the card
    """
    return card["base"] * card["stars"]


def bonus_points(card):
    """calculate the bonus points of a card based on its stars

    Args:
        card: the card dictionary

    Returns:
        int: the bonus points of the card
    """
    return card["bonus"] * card["stars"]


def describe_card(card):
    """generate a textual description of a card

    Args:
        card: the card dictionary

    Returns:
        str: the description of the card
    """
    description = f"{card['name']} ({card['stars']}*, {card['tag']})"
    description += f" | +{base_points(card)} score"
    if card["follows"] != "":
        description += f", +{bonus_points(card)} more directly after {card['follows']}"
    return description
