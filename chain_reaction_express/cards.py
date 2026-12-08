#card definitions and scoring rules for Chain Reaction Express
#bo


def make_card(name, tag, base, follows="", bonus=0):
    """Create a one-star card. 'follows' is the tag that triggers its bonus.

    Parameters
    ----------
    name : str
        Name of the card.
    tag : str
        Tag assigned to the card.
    base : int
        Base points scored by the card.
    follows : str, optional
        Tag that triggers the card's bonus.
    bonus : int, optional
        Bonus points scored when the card's condition is met.

    Returns
    -------
    dict
        A dictionary representing the card.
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
    make_card("Catalyst", "Link", 0, follows="Spark", bonus=3),
]

#the whole catalogue of cards is the starter cards plus additional cards
CATALOGUE = STARTER_CARDS + [
    make_card("Polymer Chain", "Link", 3, follows="Link", bonus=2),
    make_card("Equilibrium", "Spark", 2, follows="Link", bonus=2),
]

def base_points(card):
    """Calculate a card's base points based on its star level.

    Parameters
    ----------
    card : dict
        Card whose base points are calculated.

    Returns
    -------
    int
        Base points of the card.
    """
    return card["base"] * card["stars"]


def bonus_points(card):
    """Calculate a card's bonus points based on its star level.

    Parameters
    ----------
    card : dict
        Card whose bonus points are calculated.

    Returns
    -------
    int
        Bonus points of the card.
    """
    return card["bonus"] * card["stars"]


def describe_card(card):
    """Generate a textual description of a card.

    Parameters
    ----------
    card : dict
        Card to describe.

    Returns
    -------
    str
        Description of the card.
    """
    description = f"{card['name']} ({card['stars']}*, {card['tag']})"
    description += f" | +{base_points(card)} score"
    if card["follows"] != "":
        description += f", +{bonus_points(card)} more directly after {card['follows']}"
    return description
