#handle the three-card Token shop, purchases, sales, and escalating refresh prices
#subhu

# Handle the three-card Token shop, purchases, sales and refresh prices
# Subhadra Ghimire (SG)

import random
from .cards import CATALOGUE
from .screens import choose

BUY_PRICE = 2

# Pick 3 random cards for the shop
def generate_stock():
    return random.sample(CATALOGUE, 3)

# Buy a card if the player has enough tokens
def buy_card(stock, lineup, tokens, index):
    if tokens >= BUY_PRICE:
        card = stock.pop(index)
        lineup.append(card.copy())
        tokens = tokens - BUY_PRICE
        message = "Bought " + card["name"] + "."
    else:
        message = "Too few Tokens to buy this card."

    return tokens, message

# Sell a card for 1 token per star
def sell_card(lineup, tokens, index):
    earned = 0

    # Make sure the player has at least one card left
    if len(lineup) > 1:
        card = lineup.pop(index)
        earned = card["stars"]
        tokens = tokens + earned
        message = "Sold " + card["name"] + "."
    else:
        message = "Keep one card for the next round."

    return tokens, earned, message

# Refresh the cards and increase the refresh cost
def refresh_shop(stock, tokens, refresh_cost):
    if tokens >= refresh_cost:
        tokens = tokens - refresh_cost
        refresh_cost = refresh_cost + 1
        stock = generate_stock()
        message = "Stock refreshed."
    else:
        message = "Too few Tokens to refresh."

    return stock, tokens, refresh_cost, message

# Main shop function
def visit_shop(window, fonts, lineup, tokens, drafted):
    stock = generate_stock()
    refresh_cost = 1
    sales = 0
    selling = False
    message = "Added " + drafted + " to your lineup."

    # Repeat until the player goes to the next round
    while True:
        if selling:
            cards = lineup
            switch = "Buy cards"
            subtitle = f"{tokens} Tokens - Sell cards for 1 Token per star."
        else:
            cards = stock
            switch = "Sell cards"
            subtitle = f"{tokens} Tokens - Buy cards for {BUY_PRICE} Tokens."

        refresh = f"Refresh stock ({refresh_cost})"

        action = choose(window, fonts, "Token shop", subtitle,
                        ["Next round", switch, refresh], cards, message=message)

        if action == "Next round":
            return tokens, sales
        elif action == switch:
            selling = not selling
        elif action == refresh:
            if tokens >= refresh_cost:
                selling = False

            stock, tokens, refresh_cost, message = refresh_shop(stock, tokens, refresh_cost)

        elif selling:
            tokens, earned, message = sell_card(lineup, tokens, action)
            sales = sales + earned
        else:
            tokens, message = buy_card(stock, lineup, tokens, action)
