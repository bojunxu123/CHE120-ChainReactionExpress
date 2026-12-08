#window drawing and mouse controls for Chain Reaction Express
#bo

import pygame

from .cards import base_points

#colors
BACKGROUND = "#101E23"
PANEL = "#20343B"
PAPER = "#F3EEDC"
INK = "#182D32"
MINT = "#91E6C2"
GOLD = "#FFBB76"
MUTED = "#ACC0BE"

#short effect text shown on each card, matching the rules in scoring.py
EFFECTS = {
    "Catalyst": "x2/x3/x4 to the next card",
    "Polymer Chain": "Grows per Chain to its left",
    "Inert Element": "x2 if left card's tag differs",
    "Equilibrium": "x2 if both sides' tags match",
}


def label(surface, font, words, color, x, y):
    """Draw text on a surface.

    Parameters
    ----------
    surface : pygame.Surface
        Surface on which to draw the text.
    font : pygame.font.Font
        Font used to render the text.
    words : object
        Text or value to render.
    color : str or tuple
        Text color.
    x : int
        Horizontal position of the text.
    y : int
        Vertical position of the text.

    Returns
    -------
    None
        This function draws on ``surface`` in place.
    """
    surface.blit(font.render(str(words), True, color), (x, y))


def draw_card(window, fonts, rect, card, slot, selected, detail):
    small, body, heading = fonts
    accent = GOLD if card["tag"] == "Spark" else MINT
    pygame.draw.rect(window, PAPER, rect, border_radius=12)
    x, y = rect.x + 16, rect.y + 12
    pygame.draw.circle(window, accent, (x + 10, y + 11), 11)
    label(window, small, str(slot), INK, x + 5, y + 1)
    label(window, small, card["tag"].upper(), INK, x + 32, y)
    label(window, small, "*" * card["stars"], INK, rect.right - 48, y)
    label(window, heading, card["name"], INK, x, y + 24)
    label(window, body, f"+{base_points(card)} score", INK, x, y + 60)
    if card["name"] in EFFECTS:
        label(window, small, EFFECTS[card["name"]], INK, x, y + 88)
    if detail:
        label(window, small, detail, INK, x, y + 114)
    if selected:
        pygame.draw.rect(window, GOLD, rect.inflate(6, 6), 3, border_radius=14)


def choose(window, fonts, title, subtitle, buttons, cards=(), selected=-1,
           details=(), lines=(), message="", clickable_cards=True):
    """Show a screen until the player clicks a button or card.

    Parameters
    ----------
    window : pygame.Surface
        Game window.
    fonts : tuple
        Fonts used to render the screen.
    title : str
        Screen title.
    subtitle : str
        Supporting text displayed below the title.
    buttons : list[str]
        Button labels to display.
    cards : sequence, optional
        Cards to display.
    selected : int, optional
        Index of the initially selected card.
    details : sequence, optional
        Optional text details corresponding to the cards.
    lines : sequence[str], optional
        Additional lines of text to display.
    message : str, optional
        Message displayed near the bottom of the screen.
    clickable_cards : bool, optional
        Whether displayed cards can be clicked.

    Returns
    -------
    str or int
        Button label or selected card index.
    """
    small, body, heading = fonts
    page = max(0, selected) // 6
    while True:
        window.fill(BACKGROUND)
        label(window, small, "CHAIN REACTION EXPRESS", MINT, 32, 18)
        label(window, heading, title, PAPER, 32, 48)
        label(window, body, subtitle, MUTED, 32, 91)
        targets = []
        for index in range(page * 6, min(page * 6 + 6, len(cards))):
            position = index % 6
            rect = pygame.Rect(32 + (position % 3) * 300, 146 + (position // 3) * 164, 282, 150)
            detail = details[index] if details else ""
            draw_card(window, fonts, rect, cards[index], index + 1, index == selected, detail)
            if clickable_cards:
                targets.append((rect, index))
        for index, line in enumerate(lines):
            label(window, body, line, PAPER, 32, 150 + index * 33)

        # Keep page controls separate from the actions for the current screen.
        if len(cards) > 6:
            label(window, small, f"Page {page + 1} of {(len(cards) + 5) // 6}", MUTED, 696, 482)
            for word, x in [("Prev", 795), ("Next", 858)]:
                rect = pygame.Rect(x, 475, 58, 34)
                pygame.draw.rect(window, PANEL, rect, border_radius=6)
                label(window, small, word, PAPER, x + 9, 482)
                targets.append((rect, word))

        label(window, small, message, MINT, 32, 485)
        x = 32
        for word in buttons:
            width = body.size(word)[0] + 32
            rect = pygame.Rect(x, 534, width, 46)
            color = MINT if word == buttons[0] else PANEL
            foreground = INK if word == buttons[0] else PAPER
            pygame.draw.rect(window, color, rect, border_radius=8)
            label(window, body, word, foreground, x + 16, 545)
            targets.append((rect, word))
            x += width + 12

        pygame.display.flip()
        event = pygame.event.wait()
        if event.type == pygame.QUIT:
            raise SystemExit
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for rect, choice in targets:
                if rect.collidepoint(event.pos):
                    if choice == "Prev":
                        page = max(0, page - 1)
                    elif choice == "Next":
                        page = min((len(cards) - 1) // 6, page + 1)
                    else:
                        return choice
                    break
