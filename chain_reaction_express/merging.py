#combine matching cards of the same tier into a higher-tier card, from one up to three stars
#issa

MAX_TIER = 3
#Two 1-star cards can merge to form a 2-star card, two 2-star cards can merge to form a 3-star card, and 4 1-star cards can combine to form a 3-star card
#Two cards of the same tier can only merge with each other if they are of the same type (name)
#3-star cards cannot merge with each other, which is why the maximum tier has been set to 3
#each card is a dictionary made in cards.py, e.g. {"name": "Exotherm", "tag": "Spark", "base": 3, "follows": "", "bonus": 0, "stars": 1}
#these variables hold the dictionary keys, so card[NAME] means card["name"] and card[TIER] means card["stars"]
NAME = "name"
TIER = "stars"
BASE_SCORE = "base"

def can_cards_merge(card1,card2):
  if card1[NAME] == card2[NAME] and card1[TIER] == card2[TIER] and card1[TIER] < MAX_TIER:
    return True
  else:
    return False 

def merged_card(card1,card2):
  new_card = card1.copy() #we use .copy() here so that we can make a separate copy of card1. if new_card = card1 was instead written, then both variables would point towards the same single dictionary, which we don't want.
  new_card[TIER] = card1[TIER] + 1
  return new_card 

def find_cards_that_match(cards):
  for i in range(len(cards)):
    for j in range(i+1, len(cards)):
      if can_cards_merge(cards[i], cards[j]) == True:
        return [i,j]
  return []

def merge_all(cards):
  match = find_cards_that_match(cards)
  while match != []:
    i = match[0]
    j = match[1]
    new_card = merged_card(cards[i], cards[j])
    cards.pop(j)
    cards.pop(i)
    cards.append(new_card)
    print("Merged two", new_card[NAME], "cards into a", new_card[TIER], "star card!")
    match = find_cards_that_match(cards)  

#adds a new card (from the draft or the shop) to the player's cards, then merges any matches
def add_card(cards, new_card):
  cards.append(new_card)
  merge_all(cards)

#a card's strength is defined as its base score multiplied by its tier, so a 3-star card is 3 times stronger than its 1-star version
def card_strength(card):
  return card[BASE_SCORE] * card[TIER]

#gives the stars to display for a card, e.g. "★★★" for a 3-star card
def card_stars(card):
  return "★" * card[TIER]
