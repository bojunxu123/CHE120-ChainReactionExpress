#resolve ordered card effects and synergies for both the preview and final score breakdown
#issa

#the card format is the same as merging.py: a dictionary made in cards.py, e.g. {"name": "Exotherm", "tag": "Spark", "base": 3, "follows": "", "bonus": 0, "stars": 1}
#these variables hold the dictionary keys, so card[NAME] means card["name"], card[TIER] means card["stars"], and card[CARD_TYPE] means card["tag"]
from .cards import bonus_points

NAME = "name"
TIER = "stars"
BASE_SCORE = "base"
CARD_TYPE = "tag"

def resolve_lineup(lineup):
  """
  Work out the score of a lineup, going through the cards from left to right.

  Each card scores its base score times its number of stars. If the previous
  card's tag matches its "follows" tag, its bonus is added. A Catalyst also
  boosts the next card (x2, x3, or x4 based on its stars), a Polymer Chain
  gets stronger for each Polymer Chain before it,
  an Inert Element doubles if the card on its left is a different type,
  and an Equilibrium doubles if the cards on both sides of it are the same type.

  Parameters
  ----------
  lineup : list
      The list of cards, in the order the player arranged them.

  Returns
  -------
  tuple
      The total score, and a list with one (name, points, link) entry for each card.
  """
  total = 0
  chains_so_far = 0
  steps = [] #one entry per card in the form (name, points, link), which game.py uses for the preview and the round summary
  for i in range(len(lineup)):
    card = lineup[i] #picks out the current card
    points = card[BASE_SCORE] * card[TIER] #multiplies the current card's base score by its tier (first, second, or third star) to obtain the number of points the card has
    #remember that a card's base score hasn't been multiplied by its tier yet, multiplying the two together gives the card's total points
    link = "" #records a synergy (e.g. "Catalyst -> Exotherm") if this card gets a bonus, otherwise it stays empty
    if i > 0 and card["follows"] and lineup[i - 1][CARD_TYPE] == card["follows"]:
      points += bonus_points(card)
      link = lineup[i - 1][NAME] + " -> " + card[NAME]

    if card[NAME] == "Polymer Chain": 
      if chains_so_far > 0:
        link = "Polymer Chain -> Polymer Chain"
      points = points * (chains_so_far + 1)
      chains_so_far = chains_so_far + 1

    if card[NAME] == "Inert Element": #reminder that an inert element card doubles its points if the card to the left of it is of a different type                               
      if i > 0 and lineup[i - 1][CARD_TYPE] != card[CARD_TYPE]: #checks if there is actually a card to the left of it (determining if it's the first card or not) and checks if the card's type before it is different       
        points = points * 2 #if both of the above conditions are sastisfied, then the card's points double
        link = lineup[i - 1][NAME] + " -> " + card[NAME]

    if card[NAME] == "Equilibrium": #reminder that an equilibrium card doubles its points if the cards to the left and right of it are of the same type as each other                                   
      if i > 0 and i < len(lineup) - 1 and lineup[i - 1][CARD_TYPE] == lineup[i + 1][CARD_TYPE]: #checks that it isn't the first card in the lineup, checks if there is a card to the right, and checks if the card to the left and the card to the right are of the same type
        points = points * 2  #if all three conditions are fulfilled, then the card's points are multiplied by 2
        link = lineup[i - 1][NAME] + " -> " + card[NAME]

    if i > 0 and lineup[i - 1][NAME] == "Catalyst": #i > 0 checks to make sure it isn't the first card in the stack, and lineup[i - 1][NAME] checks to see if the card before it is a catalyst
      link = lineup[i - 1][NAME] + " -> " + card[NAME]
      if lineup[i - 1][TIER] == 1: 
        points = points * 2
      elif lineup[i - 1][TIER] == 2:
        points = points * 3
      elif lineup[i - 1][TIER] == 3:
        points = points * 4


      
    total = total + points #adds the number of points the card has to the total number of points 
    steps.append((card[NAME], points, link)) #saves this card's name, points, and synergy so the game can show them
  return total, steps

def breakdown_of_points(lineup, target):
  """
  Print each card's points, the total score, the target, and whether the round was cleared.

  Parameters
  ----------
  lineup : list
      The list of cards, in the order the player arranged them.
  target : int
      The score needed to clear the round.

  Returns
  -------
  None
  """
  total, steps = resolve_lineup(lineup) 
  for name, points, link in steps:
    print(name, "-", points, "points")
  print("Total Reaction Score:", total)
  print("Target:", target)
  if total >= target: #checks to see if the total number of points accumulated in that round is greater than the estabslished target, if so, print the following statement
    print("Round cleared!")
  else:
    print("Target missed.")
