"""The cards and scoring rules used by Chain Reaction Express."""


def make_card(name, tag, base, follows="", bonus=0):
    """Create a one-star card. 'follows' is the tag that triggers its bonus."""
    return {
        "name": name,
        "tag": tag,
        "base": base,
        "follows": follows,
        "bonus": bonus,
        "stars": 1,
    }


STARTER_CARDS = [
    make_card("Exotherm", "Spark", 3),
    make_card("Catalyst", "Link", 1, follows="Spark", bonus=3),
]

CATALOGUE = STARTER_CARDS + [
    make_card("Polymer Chain", "Link", 2, follows="Link", bonus=2),
    make_card("Equilibrium", "Spark", 2, follows="Link", bonus=2),
]


def base_points(card):
    return card["base"] * card["stars"]


def bonus_points(card):
    return card["bonus"] * card["stars"]


def describe_card(card):
    description = f"{card['name']} ({card['stars']}*, {card['tag']})"
    description += f" | +{base_points(card)} score"
    if card["follows"] != "":
        description += f", +{bonus_points(card)} more directly after {card['follows']}"
    return description
