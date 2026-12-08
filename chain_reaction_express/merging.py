#combine matching cards of the same tier into a higher-tier card, from one up to three stars
#issa

MAX_TIER = 3 #the highest number of stars a card can have
#Two 1-star cards can merge to form a 2-star card, two 2-star cards can merge to form a 3-star card, and 4 1-star cards can combine to form a 3-star card
#Two cards of the same tier can only merge with each other if they are of the same type (name)
#3-star cards cannot merge with each other, which is why the maximum tier has been set to 3
#each card is a dictionary made in cards.py, e.g. {"name": "Exotherm", "tag": "Spark", "base": 3, "follows": "", "bonus": 0, "stars": 1}
#these variables hold the dictionary keys, so card[NAME] means card["name"] and card[TIER] means card["stars"]
NAME = "name" #the key for the card's name
TIER = "stars" #the key for the card's number of stars
BASE_SCORE = "base" #the key for the card's base score

def can_cards_merge(card1,card2):
  """
  Check if two cards can be merged.

  Parameters
  ----------
  card1 : dict
      The first card.
  card2 : dict
      The second card.

  Returns
  -------
  bool
      True if the cards have the same name, the same tier, and are below the max tier. False otherwise.
  """
  #the cards must have the same name, the same number of stars, and less than 3 stars
  if card1[NAME] == card2[NAME] and card1[TIER] == card2[TIER] and card1[TIER] < MAX_TIER:
    return True #the cards can merge
  else:
    return False #the cards can not merge

def merged_card(card1,card2):
  """
  Make the new card that comes from merging two matching cards.

  Parameters
  ----------
  card1 : dict
      The first card.
  card2 : dict
      The second card. It must match card1.

  Returns
  -------
  dict
      A copy of card1 with one more star.
  """
  new_card = card1.copy() #we use .copy() here so that we can make a separate copy of card1. if new_card = card1 was instead written, then both variables would point towards the same single dictionary, which we don't want.
  new_card[TIER] = card1[TIER] + 1 #give the new card one more star
  return new_card #send back the new card

def find_cards_that_match(cards):
  """
  Find the first two cards in the list that can be merged.

  Parameters
  ----------
  cards : list
      The list of the player's cards.

  Returns
  -------
  list
      The positions [i, j] of the two cards, or an empty list [] if no cards match.
  """
  for i in range(len(cards)): #i goes through the position of every card
    for j in range(i+1, len(cards)): #j goes through the position of every card after i
      if can_cards_merge(cards[i], cards[j]) == True: #check if the two cards can merge
        return [i,j] #send back their positions and stop looking
  return [] #no cards can merge, so send back an empty list

def merge_all(cards):
  """
  Keep merging cards until there are no more matching cards.

  Parameters
  ----------
  cards : list
      The list of the player's cards. This list is changed directly.

  Returns
  -------
  None
  """
  match = find_cards_that_match(cards) #look for the first two cards that can merge
  while match != []: #keep going as long as two cards can merge
    i = match[0] #the position of the first card
    j = match[1] #the position of the second card
    new_card = merged_card(cards[i], cards[j]) #make the new card with one more star
    cards.pop(j) #remove the second card first, so the position of the first card does not change
    cards.pop(i) #remove the first card
    cards.insert(i, new_card) #put the new card where the first card was
    print("Merged two", new_card[NAME], "cards into a", new_card[TIER], "star card!") #tell the player what merged
    match = find_cards_that_match(cards) #look again, because the new card might match another card

#adds a new card (from the draft or the shop) to the player's cards, then merges any matches
def add_card(cards, new_card):
  """
  Add a new card to the player's cards, then merge any matching cards.

  Parameters
  ----------
  cards : list
      The list of the player's cards. This list is changed directly.
  new_card : dict
      The card to add.

  Returns
  -------
  None
  """
  cards.append(new_card) #add the new card to the end of the list
  merge_all(cards) #merge any cards that now match

#a card's strength is defined as its base score multiplied by its tier, so a 3-star card is 3 times stronger than its 1-star version
def card_strength(card):
  """
  Find how strong a card is.

  Parameters
  ----------
  card : dict
      The card.

  Returns
  -------
  int
      The card's base score times its number of stars.
  """
  return card[BASE_SCORE] * card[TIER] #base score times stars

#gives the stars to display for a card, e.g. "★★★" for a 3-star card
def card_stars(card):
  """
  Get the stars to show for a card.

  Parameters
  ----------
  card : dict
      The card.

  Returns
  -------
  str
      One "★" for each star, e.g. "★★★" for a 3-star card.
  """
  return "★" * card[TIER] #repeat the star symbol once for each star
