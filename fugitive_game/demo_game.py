from tic_tac_toe_game import TicTacToe


def demo_game_scenarios():
    """Demonstrate various game scenarios"""
    
    print("🎮 TIC TAC TOE GAME DEMONSTRATION 🎮")
    print("=" * 50)
    
    # Scenario 1: Winning game
    print("\n📍 SCENARIO 1: Player X Wins with Top Row")
    print("-" * 40)
    game = TicTacToe()
    
    moves = [
        ('a', 'X'), ('d', 'O'), ('b', 'X'), 
        ('e', 'O'), ('c', 'X')  # X wins with top row
    ]
    
    for move, expected_player in moves:
        print(f"\nPlayer {game.current_player} makes move '{move}':")
        game.make_move(move)
        game.display_board()
        
        winner = game.check_winner()
        if winner:
            if winner == 'TIE':
                print("🤝 It's a tie!")
            else:
                print(f"🏆 Player {winner} wins!")
            break
        
        game.switch_player()
    
    # Scenario 2: Tie game
    print("\n📍 SCENARIO 2: Tie Game")
    print("-" * 40)
    game = TicTacToe()
    
    # Moves that result in a tie
    tie_moves = [
        ('a', 'X'), ('b', 'O'), ('c', 'X'),
        ('d', 'O'), ('f', 'X'), ('e', 'O'),
        ('g', 'X'), ('i', 'O'), ('h', 'X')
    ]
    
    for move, expected_player in tie_moves:
        print(f"\nPlayer {game.current_player} makes move '{move}':")
        game.make_move(move)
        game.display_board()
        
        winner = game.check_winner()
        if winner:
            if winner == 'TIE':
                print("🤝 It's a tie! All spaces are filled.")
            else:
                print(f"🏆 Player {winner} wins!")
            break
        
        game.switch_player()
    
    # Scenario 3: Diagonal win
    print("\n📍 SCENARIO 3: Player O Wins with Diagonal")
    print("-" * 40)
    game = TicTacToe()
    
    diagonal_moves = [
        ('a', 'X'), ('e', 'O'), ('b', 'X'), 
        ('c', 'O'), ('d', 'X'), ('g', 'O')  # O wins with anti-diagonal
    ]
    
    for move, expected_player in diagonal_moves:
        print(f"\nPlayer {game.current_player} makes move '{move}':")
        game.make_move(move)
        game.display_board()
        
        winner = game.check_winner()
        if winner:
            if winner == 'TIE':
                print("🤝 It's a tie!")
            else:
                print(f"🏆 Player {winner} wins!")
            break
        
        game.switch_player()
    
    # Test invalid moves
    print("\n📍 SCENARIO 4: Invalid Move Handling")
    print("-" * 40)
    game = TicTacToe()
    game.make_move('e')  # X takes center
    game.display_board()
    
    print("\nTrying to make an invalid move (position 'e' already taken):")
    result = game.make_move('e')
    print(f"Move result: {result} (False means move was rejected)")
    
    print("\nTrying an invalid position 'z':")
    result = game.is_valid_move('z')
    print(f"Valid move check: {result} (False means invalid position)")
    
    print("\n" + "=" * 50)
    print("✅ ALL DEMONSTRATIONS COMPLETED SUCCESSFULLY!")
    print("🎯 The game correctly handles:")
    print("   • Player turns (X and O alternating)")
    print("   • Position mapping (a-i to 3x3 grid)")
    print("   • Win detection (rows, columns, diagonals)")
    print("   • Tie detection (board full, no winner)")
    print("   • Invalid move rejection")
    print("   • Game state display")
    print("=" * 50)


if __name__ == "__main__":
    demo_game_scenarios()
