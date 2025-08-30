"""
Comprehensive tests for the Fugitive Game

Tests cover:
- Card creation and validation
- Game state management
- Criminal turn logic
- Detective guessing logic
- Win conditions
- Edge cases
"""

import unittest
from unittest.mock import patch, MagicMock
from fugitive_game import Card, GameState, FugitiveGame


class TestCard(unittest.TestCase):
    """Test the Card dataclass"""
    
    def test_card_creation(self):
        """Test basic card creation"""
        card = Card(hideout=5, jump=2)
        self.assertEqual(card.hideout, 5)
        self.assertEqual(card.jump, 2)
    
    def test_card_equality(self):
        """Test card equality comparison"""
        card1 = Card(hideout=5, jump=2)
        card2 = Card(hideout=5, jump=2)
        card3 = Card(hideout=6, jump=2)
        
        self.assertEqual(card1, card2)
        self.assertNotEqual(card1, card3)


class TestGameState(unittest.TestCase):
    """Test the GameState class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.game_state = GameState()
    
    def test_initial_state(self):
        """Test initial game state"""
        self.assertEqual(self.game_state.criminal_position, 1)
        self.assertEqual(len(self.game_state.criminal_hand), 0)
        self.assertEqual(len(self.game_state.played_cards), 0)
        self.assertEqual(len(self.game_state.jump_history), 0)
        self.assertFalse(self.game_state.game_over)
        self.assertIsNone(self.game_state.winner)
        self.assertEqual(self.game_state.turn_count, 0)
    
    def test_generate_criminal_hand(self):
        """Test criminal hand generation"""
        self.game_state.generate_criminal_hand(hand_size=5)
        
        self.assertEqual(len(self.game_state.criminal_hand), 5)
        
        # Check that all cards are valid
        for card in self.game_state.criminal_hand:
            self.assertGreaterEqual(card.hideout, 1)
            self.assertLessEqual(card.hideout, 42)
            self.assertGreaterEqual(card.jump, 1)
        
        # Check that card 42 is included
        hideouts = [card.hideout for card in self.game_state.criminal_hand]
        self.assertIn(42, hideouts)
    
    def test_can_play_card(self):
        """Test card playability validation"""
        # Add some test cards
        card1 = Card(hideout=1, jump=2)
        card2 = Card(hideout=5, jump=3)
        card3 = Card(hideout=10, jump=1)
        
        self.game_state.criminal_hand = [card1, card2, card3]
        
        # Can play card at current position or higher
        self.assertTrue(self.game_state.can_play_card(card1))
        self.assertTrue(self.game_state.can_play_card(card2))
        self.assertTrue(self.game_state.can_play_card(card3))
        
        # Move to position 5
        self.game_state.criminal_position = 5
        
        # Can't play card below current position
        self.assertFalse(self.game_state.can_play_card(card1))
        # Can play cards at or above current position
        self.assertTrue(self.game_state.can_play_card(card2))
        self.assertTrue(self.game_state.can_play_card(card3))
        
        # Can't play card not in hand
        card_not_in_hand = Card(hideout=15, jump=2)
        self.assertFalse(self.game_state.can_play_card(card_not_in_hand))
    
    def test_play_card_basic(self):
        """Test basic card playing"""
        card = Card(hideout=5, jump=3)
        self.game_state.criminal_hand = [card]
        
        result = self.game_state.play_card(card)
        
        self.assertTrue(result)
        self.assertEqual(self.game_state.criminal_position, 5)
        self.assertEqual(len(self.game_state.played_cards), 1)
        self.assertEqual(self.game_state.played_cards[0], card)
        self.assertEqual(self.game_state.jump_history, [3])
        self.assertEqual(len(self.game_state.criminal_hand), 0)
        self.assertEqual(self.game_state.turn_count, 1)
    
    def test_play_card_with_additional_jumps(self):
        """Test playing card with additional jump cards"""
        hideout_card = Card(hideout=5, jump=2)
        jump_card1 = Card(hideout=10, jump=3)
        jump_card2 = Card(hideout=15, jump=1)
        
        self.game_state.criminal_hand = [hideout_card, jump_card1, jump_card2]
        
        result = self.game_state.play_card(hideout_card, [jump_card1, jump_card2])
        
        self.assertTrue(result)
        self.assertEqual(self.game_state.criminal_position, 5)
        self.assertEqual(len(self.game_state.played_cards), 3)  # All cards used
        self.assertEqual(self.game_state.jump_history, [6])  # 2+3+1
        self.assertEqual(len(self.game_state.criminal_hand), 0)
    
    def test_play_card_invalid_moves(self):
        """Test invalid card plays"""
        card1 = Card(hideout=1, jump=2)
        card2 = Card(hideout=5, jump=3)
        
        self.game_state.criminal_hand = [card1]
        self.game_state.criminal_position = 5  # Above card1's hideout
        
        # Can't play card below current position
        result = self.game_state.play_card(card1)
        self.assertFalse(result)
        
        # Can't play card not in hand
        result = self.game_state.play_card(card2)
        self.assertFalse(result)
        
        # Can't use jump card not in hand
        self.game_state.criminal_hand = [card2]
        self.game_state.criminal_position = 1
        result = self.game_state.play_card(card2, [card1])
        self.assertFalse(result)
    
    def test_win_condition_card_42(self):
        """Test winning by playing card 42"""
        win_card = Card(hideout=42, jump=1)
        self.game_state.criminal_hand = [win_card]
        
        result = self.game_state.play_card(win_card)
        
        self.assertTrue(result)
        self.assertTrue(self.game_state.game_over)
        self.assertEqual(self.game_state.criminal_position, 42)
    
    def test_detective_guess_correct(self):
        """Test correct detective guess"""
        # Set up a finished game
        card1 = Card(hideout=5, jump=2)
        card2 = Card(hideout=42, jump=1)
        
        self.game_state.criminal_hand = [card1, card2]
        self.game_state.play_card(card1)
        self.game_state.play_card(card2)
        
        # Detective guesses correctly
        result = self.game_state.detective_guess([5, 42])
        
        self.assertTrue(result)
        self.assertEqual(self.game_state.winner, "Detective")
    
    def test_detective_guess_incorrect(self):
        """Test incorrect detective guess"""
        # Set up a finished game
        card1 = Card(hideout=5, jump=2)
        card2 = Card(hideout=42, jump=1)
        
        self.game_state.criminal_hand = [card1, card2]
        self.game_state.play_card(card1)
        self.game_state.play_card(card2)
        
        # Detective guesses incorrectly
        result = self.game_state.detective_guess([3, 42])
        
        self.assertFalse(result)
        self.assertEqual(self.game_state.winner, "Criminal")
    
    def test_detective_guess_before_game_over(self):
        """Test detective can't guess before game is over"""
        result = self.game_state.detective_guess([1, 2, 3])
        self.assertFalse(result)


class TestFugitiveGame(unittest.TestCase):
    """Test the FugitiveGame class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.game = FugitiveGame()
    
    def test_game_initialization(self):
        """Test game initialization"""
        self.assertIsInstance(self.game.state, GameState)
        self.assertGreater(len(self.game.state.criminal_hand), 0)
    
    @patch('builtins.input')
    @patch('builtins.print')
    def test_criminal_turn_basic_move(self, mock_print, mock_input):
        """Test a basic criminal turn"""
        # Set up a simple hand
        card = Card(hideout=5, jump=2)
        self.game.state.criminal_hand = [card]
        
        # Mock user input: choose card 1, no additional jumps
        mock_input.side_effect = ['1', '0']
        
        result = self.game.criminal_turn()
        
        self.assertTrue(result)  # Game continues
        self.assertEqual(self.game.state.criminal_position, 5)
        self.assertEqual(len(self.game.state.played_cards), 1)
    
    @patch('builtins.input')
    @patch('builtins.print')
    def test_criminal_turn_win_condition(self, mock_print, mock_input):
        """Test criminal winning by playing card 42"""
        # Set up hand with winning card
        win_card = Card(hideout=42, jump=1)
        self.game.state.criminal_hand = [win_card]
        self.game.state.criminal_position = 40  # Close to winning
        
        # Mock user input: choose card 1, no additional jumps
        mock_input.side_effect = ['1', '0']
        
        result = self.game.criminal_turn()
        
        self.assertFalse(result)  # Game should end
        self.assertTrue(self.game.state.game_over)
        self.assertEqual(self.game.state.criminal_position, 42)
    
    @patch('builtins.input')
    @patch('builtins.print')
    def test_detective_turn_correct_guess(self, mock_print, mock_input):
        """Test detective making correct guess"""
        # Set up finished game state
        self.game.state.game_over = True
        self.game.state.played_cards = [Card(hideout=5, jump=2), Card(hideout=42, jump=1)]
        self.game.state.jump_history = [2, 1]
        
        # Mock detective input
        mock_input.return_value = '5, 42'
        
        result = self.game.detective_turn()
        
        self.assertFalse(result)  # Game ends
        self.assertEqual(self.game.state.winner, "Detective")
    
    @patch('builtins.input')
    @patch('builtins.print')
    def test_detective_turn_incorrect_guess(self, mock_print, mock_input):
        """Test detective making incorrect guess"""
        # Set up finished game state
        self.game.state.game_over = True
        self.game.state.played_cards = [Card(hideout=5, jump=2), Card(hideout=42, jump=1)]
        self.game.state.jump_history = [2, 1]
        
        # Mock detective input (wrong guess)
        mock_input.return_value = '3, 42'
        
        result = self.game.detective_turn()
        
        self.assertFalse(result)  # Game ends
        self.assertEqual(self.game.state.winner, "Criminal")


class TestGameIntegration(unittest.TestCase):
    """Integration tests for complete game scenarios"""
    
    def test_complete_game_criminal_wins(self):
        """Test a complete game where criminal wins"""
        game_state = GameState()
        
        # Set up specific cards for predictable test
        card1 = Card(hideout=10, jump=5)
        card2 = Card(hideout=20, jump=3)
        card3 = Card(hideout=42, jump=2)
        
        game_state.criminal_hand = [card1, card2, card3]
        
        # Play through the game
        self.assertTrue(game_state.play_card(card1))
        self.assertEqual(game_state.criminal_position, 10)
        
        self.assertTrue(game_state.play_card(card2))
        self.assertEqual(game_state.criminal_position, 20)
        
        self.assertTrue(game_state.play_card(card3))
        self.assertEqual(game_state.criminal_position, 42)
        self.assertTrue(game_state.game_over)
        
        # Detective guesses incorrectly
        result = game_state.detective_guess([10, 21, 42])  # Wrong middle card
        self.assertFalse(result)
        self.assertEqual(game_state.winner, "Criminal")
    
    def test_complete_game_detective_wins(self):
        """Test a complete game where detective wins"""
        game_state = GameState()
        
        # Set up specific cards
        card1 = Card(hideout=8, jump=4)
        card2 = Card(hideout=15, jump=2)
        card3 = Card(hideout=42, jump=1)
        
        game_state.criminal_hand = [card1, card2, card3]
        
        # Play through the game
        game_state.play_card(card1)
        game_state.play_card(card2) 
        game_state.play_card(card3)
        
        # Detective guesses correctly
        result = game_state.detective_guess([8, 15, 42])
        self.assertTrue(result)
        self.assertEqual(game_state.winner, "Detective")
    
    def test_game_with_jump_combinations(self):
        """Test game with complex jump combinations"""
        game_state = GameState()
        
        hideout_card = Card(hideout=15, jump=2)
        jump_card1 = Card(hideout=25, jump=3)
        jump_card2 = Card(hideout=35, jump=1)
        final_card = Card(hideout=42, jump=1)
        
        game_state.criminal_hand = [hideout_card, jump_card1, jump_card2, final_card]
        
        # Play card with additional jumps
        self.assertTrue(game_state.play_card(hideout_card, [jump_card1, jump_card2]))
        self.assertEqual(game_state.criminal_position, 15)
        self.assertEqual(game_state.jump_history, [6])  # 2+3+1
        self.assertEqual(len(game_state.played_cards), 3)  # All jump cards recorded
        
        # Play final card
        self.assertTrue(game_state.play_card(final_card))
        self.assertTrue(game_state.game_over)


class TestEdgeCases(unittest.TestCase):
    """Test edge cases and error conditions"""
    
    def test_empty_hand(self):
        """Test behavior with empty hand"""
        game_state = GameState()
        fake_card = Card(hideout=5, jump=2)
        
        result = game_state.play_card(fake_card)
        self.assertFalse(result)
    
    def test_invalid_card_ranges(self):
        """Test cards with invalid hideout numbers"""
        game_state = GameState()
        
        # Cards should be 1-42, but test edge behavior
        card_zero = Card(hideout=0, jump=1)
        card_high = Card(hideout=50, jump=1)
        
        game_state.criminal_hand = [card_zero, card_high]
        
        # These should work programmatically even if unusual
        self.assertTrue(game_state.can_play_card(card_zero))
        self.assertTrue(game_state.can_play_card(card_high))
    
    def test_detective_guess_empty_list(self):
        """Test detective guessing with empty list"""
        game_state = GameState()
        game_state.game_over = True
        
        result = game_state.detective_guess([])
        # Should only work if no cards were actually played
        self.assertEqual(result, len(game_state.played_cards) == 0)
    
    def test_duplicate_cards_in_hand(self):
        """Test behavior with duplicate cards in hand"""
        game_state = GameState()
        
        card1 = Card(hideout=5, jump=2)
        card2 = Card(hideout=5, jump=2)  # Identical card
        
        game_state.criminal_hand = [card1, card2]
        
        # Should be able to play one
        self.assertTrue(game_state.play_card(card1))
        self.assertEqual(len(game_state.criminal_hand), 1)
        
        # The remaining card should still be playable if valid
        game_state.criminal_position = 1  # Reset position
        self.assertTrue(game_state.can_play_card(card2))


def run_tests():
    """Run all tests"""
    unittest.main(verbosity=2)


if __name__ == '__main__':
    run_tests()
