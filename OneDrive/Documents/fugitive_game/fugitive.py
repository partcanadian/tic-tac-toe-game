"""
Fugitive Game Rules (Original Notes)

This file contains the original game description that was used to create the implementation.
The actual playable game is in fugitive_game.py

Game Description:
- 1 Marshall (Detective) vs 1 Criminal
- 42 possible hideout locations where the criminal can hide
- At any point, criminal has a certain set of cards
- They can play the cards face down, such that they correspond to where they have hidden them
- These correspond to hideouts of the things they hide
- If they play hideout 42, they win; but they can't play it if they don't have the card

Game Mechanics:
- They start at position 1, they have a certain set of cards that they can play to proceed to the next number
- They can also increase the distance they can jump (and play a card above it which corresponds to an extension)
- Example: card has number and a jump number, you can play a number on top of your main card which increases the jump distance by 2
- So you start at 1, go to 4 from a 4 card, and then can jump by 2 by a +2

Detective/Marshall Rules:
- Marshall is trying to figure out hideouts criminal is using, if they figure them out they win
- If the criminal plays the 42, they can say they played it, marshall can try detecting all the hideouts but if they get 1 wrong they lose (only happens at end)
- Detective can only guess any number of cards or numbers in that turn, but they must all be correct at that time
- So if they say 2 3 7, and two are correct, if one is not they get 0
- The detective may not get any information other than that a card is played, but except the number of jumps

Example Play:
- Play 7, burn 4 with 1 jump and 6 which has 2 jumps, that's a jump of 3 on the 7 (so now you're at 10)
- But you know this would be not 4 or 6 cause they were used for a jump, but the detective knows nothing about the 7
- Even though jump range was 2, could be 1 or 2
- Just because on a prev 1 you could reach 20 but played 16
- So you're getting to the decided number; the detective can guess any number of cards, but they all have to be correct

Note: This file has been converted to documentation. The actual game implementation is in fugitive_game.py
"""

# This file serves as documentation only.
# To play the game, run: python fugitive_game.py
# To run tests, run: python test_fugitive_game.py