"""
Fugitive Game - Terminal Interactive Version

Game Rules:
- 1 Marshall (Detective) vs 1 Criminal
- 42 possible hideout locations (numbered 1-42)
- Criminal starts at position 1, goal is to reach 42
- Criminal has cards with hideout numbers and jump values
- Criminal plays cards face down (detective can't see hideout numbers)
- Detective can see jump distances used but not the actual hideout cards
- Criminal wins by playing hideout 42
- Detective wins by correctly guessing all hideouts used when criminal claims to reach 42
- Detective must guess ALL cards correctly or loses
"""

import random
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass


@dataclass
class Card:
    """Represents a hideout card with a location number and jump value"""
    hideout: int  # 1-42
    jump: int     # Jump distance this card provides


class GameState:
    """Manages the current state of the fugitive game"""
    
    def __init__(self):
        self.criminal_position = 1
        self.criminal_hand: List[Card] = []
        self.deck: List[Card] = []  # Remaining cards in deck
        self.played_cards: List[Card] = []  # Cards criminal has played
        self.jump_history: List[int] = []   # Jump distances detective can see
        self.discovered_hideouts: Set[int] = set()  # Hideouts detective has correctly guessed
        self.actual_hideouts: Set[int] = set()  # Hideouts criminal has actually reached
        self.game_over = False
        self.winner = None
        self.turn_count = 0
        
    def generate_criminal_hand(self, hand_size: int = 8) -> None:
        """Generate a randomized hand for the criminal"""
        # Create deck of all possible cards
        self.deck = []
        for hideout in range(1, 43):  # 1-42
            # Each card has a base jump value plus some randomization
            base_jump = max(1, hideout // 10)  # Rough scaling
            jump = random.randint(max(1, base_jump - 1), base_jump + 2)
            self.deck.append(Card(hideout, jump))
        
        # Shuffle and deal hand
        random.shuffle(self.deck)
        self.criminal_hand = self.deck[:hand_size]
        self.deck = self.deck[hand_size:]  # Remaining cards in deck
        
        # Ensure criminal has card 42 (win condition)
        if not any(card.hideout == 42 for card in self.criminal_hand):
            # Replace a random card with card 42
            random_idx = random.randint(0, len(self.criminal_hand) - 1)
            self.criminal_hand[random_idx] = Card(42, random.randint(1, 5))
    
    def can_play_card(self, card: Card) -> bool:
        """Check if criminal can legally play a card"""
        return card in self.criminal_hand and card.hideout >= self.criminal_position
    
    def has_valid_moves(self) -> bool:
        
        """Check if criminal has any valid moves available"""
        return any(self.can_play_card(card) for card in self.criminal_hand)
    
    def draw_card(self) -> Optional[Card]:
        """Draw a card from the deck if available"""
        if self.deck:
            card = self.deck.pop(0)
            self.criminal_hand.append(card)
            return card
        return None
    
    def can_draw_card(self) -> bool:
        """Check if there are cards left in the deck to draw"""
        return len(self.deck) > 0
    
    def play_card(self, card: Card, additional_jumps: List[Card] = None) -> bool:
        """
        Criminal plays a hideout card with optional additional jump cards
        Returns True if successful, False if illegal move
        """
        if not self.can_play_card(card):
            return False
        
        # Calculate total jump distance
        total_jump = card.jump
        jump_cards_used = []
        
        if additional_jumps:
            for jump_card in additional_jumps:
                if jump_card in self.criminal_hand and jump_card != card:
                    total_jump += jump_card.jump
                    jump_cards_used.append(jump_card)
                else:
                    return False  # Invalid jump card
        
        # Update position
        self.criminal_position = card.hideout
        
        # Record the play
        self.played_cards.append(card)
        self.actual_hideouts.add(card.hideout)
        self.jump_history.append(total_jump)
        
        # Remove used cards from hand
        self.criminal_hand.remove(card)
        for jump_card in jump_cards_used:
            self.criminal_hand.remove(jump_card)
            self.played_cards.append(jump_card)  # Track all used cards
        
        self.turn_count += 1
        
        # Check win condition
        if card.hideout == 42:
            self.game_over = True
            # Don't declare winner yet - detective gets to guess
        
        return True
    
    def detective_guess_midgame(self, guessed_hideouts: List[int]) -> Tuple[bool, List[int]]:
        """
        Detective makes a guess during the game about which hideouts were used
        Returns (success, newly_discovered_hideouts)
        """
        # Get actual hideouts played (only main hideout cards, not jump-only cards)
       
        
        # Check if all guesses are correct and not already discovered
        newly_discovered = []
        for guess in guessed_hideouts:
            if guess in self.actual_hideouts and guess not in self.discovered_hideouts:
                newly_discovered.add(guess)
            elif guess not in self.actual_hideouts:
                # One wrong guess means no information gained
                return False, []
        
        # All guesses were correct, add to discovered hideouts
        self.discovered_hideouts.extend(newly_discovered)
        
        # Check if detective has discovered all hideouts used so far
        if set(self.discovered_hideouts) == set(self.actual_hideouts) and len(self.actual_hideouts) > 0:
            self.game_over = True
            self.winner = "Detective"
        
        return True, newly_discovered

    def detective_guess_final(self, guessed_hideouts: List[int]) -> bool:
        """
        Detective's final guess when criminal reaches 42
        Returns True if all guesses are correct, False otherwise
        """
        if not self.game_over:
            return False
        
        # Get actual hideouts played (not including jump-only cards)
        actual_hideouts = []
        for i, card in enumerate(self.played_cards):
            if i < len(self.jump_history):  # Only hideout cards, not jump-only cards
                actual_hideouts.append(card.hideout)
        
        # Sort both lists for comparison
        guessed_hideouts.sort()
        actual_hideouts.sort()
        
        # Detective wins if they guess all hideouts correctly
        if guessed_hideouts == actual_hideouts:
            self.winner = "Detective"
            return True
        else:
            self.winner = "Criminal"
            return False


class FugitiveGame:
    """Main game controller for terminal interface"""
    
    def __init__(self):
        self.state = GameState()
        self.state.generate_criminal_hand()
    
    def display_criminal_hand(self) -> None:
        """Display criminal's current hand"""
        print("\n=== CRIMINAL'S HAND ===")
        for i, card in enumerate(self.state.criminal_hand):
            print(f"{i+1}. Hideout {card.hideout} (Jump: {card.jump})")
    
    def display_game_info(self, show_to_detective: bool = False) -> None:
        """Display current game information"""
        print(f"\n=== GAME STATUS ===")
        print(f"Turn: {self.state.turn_count + 1}")
        
        if not show_to_detective:
            print(f"Criminal Position: {self.state.criminal_position}")
            print(f"Cards in hand: {len(self.state.criminal_hand)}")
            print(f"Cards left in deck: {len(self.state.deck)}")
        
        if self.state.jump_history:
            print(f"Jump History (visible to detective): {self.state.jump_history}")
        else:
            print("No moves played yet")
            
        if show_to_detective and self.state.discovered_hideouts:
            print(f"Discovered Hideouts: {sorted(self.state.discovered_hideouts)}")
        elif show_to_detective:
            print("Discovered Hideouts: None yet")
    
    def criminal_turn(self) -> bool:
        """Handle criminal's turn, returns True if game should continue"""
        print("\n" + "="*50)
        print("CRIMINAL'S TURN")
        print("="*50)
        
        self.display_game_info()
        self.display_criminal_hand()
        
        # Check if criminal has valid moves
        if not self.state.has_valid_moves():
            print("\n⚠️  WARNING: You have no valid moves with your current hand!")
            
            # Offer chance to draw a card before being stuck
            if self.state.can_draw_card():
                while True:
                    draw_choice = input("Do you want to draw a card before ending your turn? (y/n): ").strip().lower()
                    if draw_choice in ['y', 'yes']:
                        drawn_card = self.state.draw_card()
                        print(f"You drew: Hideout {drawn_card.hideout} (Jump: {drawn_card.jump})")
                        
                        # Check again if they now have valid moves
                        if self.state.has_valid_moves():
                            print("You now have valid moves! Continue with your turn.")
                            break
                        else:
                            print("Still no valid moves. Your turn ends.")
                            return True  # End turn, proceed to detective
                    elif draw_choice in ['n', 'no']:
                        print("You choose not to draw. Your turn ends.")
                        return True  # End turn, proceed to detective
                    else:
                        print("Please enter 'y' or 'n'.")
            else:
                print("No cards left in deck. Your turn ends.")
                return True  # End turn, proceed to detective
        
        # Choose hideout card
        while True:
            try:
                choice = input(f"\nChoose hideout card (1-{len(self.state.criminal_hand)}): ").strip()
                if choice.lower() == 'quit':
                    return False
                
                card_idx = int(choice) - 1
                if 0 <= card_idx < len(self.state.criminal_hand):
                    hideout_card = self.state.criminal_hand[card_idx]
                    break
                else:
                    print("Invalid choice. Try again.")
            except ValueError:
                print("Please enter a number.")
        
        # Check if card can be played
        if not self.state.can_play_card(hideout_card):
            print(f"Cannot play hideout {hideout_card.hideout} - you're at position {self.state.criminal_position}")
            return True  # Try again
        
        # Choose additional jump cards
        additional_jumps = []
        remaining_cards = [c for c in self.state.criminal_hand if c != hideout_card]
        
        if remaining_cards:
            print(f"\nAvailable cards for additional jumps:")
            for i, card in enumerate(remaining_cards):
                print(f"{i+1}. Hideout {card.hideout} (Jump: {card.jump})")
            
            print("0. No additional jumps")
            
            while True:
                try:
                    choice = input("Choose additional jump cards (comma-separated, or 0 for none): ").strip()
                    if choice == '0':
                        break
                    
                    if choice:
                        indices = [int(x.strip()) - 1 for x in choice.split(',')]
                        for idx in indices:
                            if 0 <= idx < len(remaining_cards):
                                additional_jumps.append(remaining_cards[idx])
                            else:
                                print(f"Invalid index: {idx + 1}")
                                additional_jumps = []
                                break
                        if additional_jumps or choice == '0':
                            break
                    else:
                        break
                except ValueError:
                    print("Please enter valid numbers separated by commas.")
        
        # Play the move
        if self.state.play_card(hideout_card, additional_jumps):
            total_jump = hideout_card.jump + sum(card.jump for card in additional_jumps)
            print(f"\nPlayed: Hideout {hideout_card.hideout}")
            if additional_jumps:
                jump_cards_str = ", ".join(f"Hideout {c.hideout} (+{c.jump})" for c in additional_jumps)
                print(f"Additional jumps: {jump_cards_str}")
            print(f"Total jump distance: {total_jump}")
            print(f"New position: {self.state.criminal_position}")
            
            if hideout_card.hideout == 42:
                print("\n🎉 CRIMINAL REACHED HIDEOUT 42! 🎉")
                print("Detective gets one chance to guess all hideouts used...")
                return False  # End criminal turns, move to detective guess
            
            # Offer option to draw a card after successful move
            self.offer_card_draw()
            
            # After criminal plays, detective gets a chance to guess
            self.detective_midgame_guess()
            
            # Check if detective won by discovering all hideouts
            if self.state.game_over and self.state.winner == "Detective":
                return False
            
            return True
        else:
            print("Invalid move! Try again.")
            return True
    
    def offer_card_draw(self) -> None:
        """Offer criminal the option to draw a card after their move"""
        if self.state.can_draw_card():
            while True:
                draw_choice = input(f"\nDo you want to draw a card? (y/n) [Cards left in deck: {len(self.state.deck)}]: ").strip().lower()
                if draw_choice in ['y', 'yes']:
                    drawn_card = self.state.draw_card()
                    print(f"You drew: Hideout {drawn_card.hideout} (Jump: {drawn_card.jump})")
                    print(f"Cards remaining in deck: {len(self.state.deck)}")
                    break
                elif draw_choice in ['n', 'no']:
                    print("You choose not to draw a card.")
                    break
                else:
                    print("Please enter 'y' or 'n'.")
        else:
            print("\nNo cards left in the deck to draw.")
    
    def detective_midgame_guess(self) -> None:
        """Handle detective's mid-game guessing opportunity"""
        print("\n" + "="*50)
        print("DETECTIVE'S TURN - GUESS HIDEOUTS")
        print("="*50)
        
        self.display_game_info(show_to_detective=True)
        
        print("\nDetective, you can now guess any hideouts you think the criminal has used.")
        print("You must guess ALL hideouts correctly to get information.")
        print("If you get even one wrong, you learn nothing!")
        print("Type 'skip' to skip guessing this turn.")
        
        while True:
            try:
                guess_input = input("\nEnter your guesses (comma-separated hideout numbers) or 'skip': ").strip()
                
                if guess_input.lower() == 'skip':
                    print("Detective skips guessing this turn.")
                    return
                
                guesses = [int(x.strip()) for x in guess_input.split(',')]
                
                if all(1 <= guess <= 42 for guess in guesses):
                    break
                else:
                    print("All guesses must be between 1 and 42.")
            except ValueError:
                print("Please enter valid numbers separated by commas or 'skip'.")
        
        # Check the guess
        success, newly_discovered = self.state.detective_guess_midgame(guesses)
        
        if success:
            if newly_discovered:
                print(f"\n✅ SUCCESS! You correctly identified these new hideouts: {sorted(newly_discovered)}")
                print(f"Total discovered hideouts: {sorted(self.state.discovered_hideouts)}")
                
                if self.state.game_over and self.state.winner == "Detective":
                    print("\n🕵️ DETECTIVE WINS! You've discovered all the criminal's hideouts!")
            else:
                print("\n✅ All your guesses were correct, but you already knew these hideouts.")
        else:
            print("\n❌ INCORRECT! At least one of your guesses was wrong. You learn nothing.")
    
    def detective_turn(self) -> bool:
        """Handle detective's final guess"""
        print("\n" + "="*50)
        print("DETECTIVE'S TURN - FINAL GUESS")
        print("="*50)
        
        self.display_game_info(show_to_detective=True)
        
        print(f"\nThe criminal claims to have reached hideout 42!")
        print(f"Based on the jump history: {self.state.jump_history}")
        print(f"You must guess ALL hideouts the criminal used.")
        print(f"If you get even one wrong, you lose!")
        
        while True:
            try:
                guess_input = input("\nEnter your guesses (comma-separated hideout numbers): ").strip()
                guesses = [int(x.strip()) for x in guess_input.split(',')]
                
                if all(1 <= guess <= 42 for guess in guesses):
                    break
                else:
                    print("All guesses must be between 1 and 42.")
            except ValueError:
                print("Please enter valid numbers separated by commas.")
        
        # Check the guess
        correct = self.state.detective_guess_final(guesses)
        
        print(f"\n" + "="*50)
        print("GAME OVER")
        print("="*50)
        
        # Reveal the truth
        actual_hideouts = []
        for i, card in enumerate(self.state.played_cards):
            if i < len(self.state.jump_history):  # Only hideout cards, not jump-only cards
                actual_hideouts.append(card.hideout)
        
        print(f"Your guesses: {sorted(guesses)}")
        print(f"Actual hideouts: {sorted(actual_hideouts)}")
        
        if correct:
            print("🕵️ DETECTIVE WINS! All guesses were correct!")
        else:
            print("🏃 CRIMINAL ESCAPES! Detective guessed incorrectly!")
        
        return False
    
    def play(self) -> None:
        """Main game loop"""
        print("🎮 WELCOME TO FUGITIVE 🎮")
        print("\nA game of cat and mouse between a criminal and detective!")
        print("Criminal: Reach hideout 42 without being caught")
        print("Detective: Guess all hideouts used when the criminal claims victory")
        print("\nType 'quit' at any time to exit.\n")
        
        # Criminal turns
        while not self.state.game_over:
            if not self.criminal_turn():
                break
        
        # Detective's final guess if criminal reached 42
        if self.state.game_over and self.state.winner is None:
            self.detective_turn()


def main():
    """Run the fugitive game"""
    game = FugitiveGame()
    game.play()


if __name__ == "__main__":
    main()
