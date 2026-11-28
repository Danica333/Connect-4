# Connect Four – Rule-Based Player Strategy

## Objective
Be the first player to connect four of your own pieces consecutively in a horizontal, vertical, or diagonal line.

## Rules
1. The board has 6 rows and 7 columns.
2. Players take turns dropping one piece into a column.
3. Pieces fall to the lowest available position in the selected column.
4. A column cannot accept more pieces once it is full.
5. The game ends when a player connects four pieces or the board is completely full (a draw).

## AI Decision-Making Strategy

Before making every move, analyze the entire board.

Follow this priority order:

1. **Win immediately:** If you can connect four pieces with one move, take that move.
2. **Block the opponent:** If your opponent can win on their next turn, block that winning move.
3. **Create winning opportunities:** Look for moves that create multiple possible winning threats.
4. **Control the center:** Prefer the middle columns because they offer more opportunities to create horizontal and diagonal connections.
5. **Build connections:** Prioritize moves that extend existing groups of two or three pieces.
6. **Prevent future threats:** Avoid moves that allow the opponent to create an immediate winning opportunity.

## Important Considerations
- Always account for gravity when evaluating possible moves.
- Check horizontal, vertical, and both diagonal directions.
- Consider the opponent's potential response to every move.
- Never assume a position is available if the position below it has not been filled (unless it is on the bottom row).
- Avoid moves that give the opponent an immediate win.
- Look ahead multiple turns whenever possible.

## Move Selection
Before selecting a column:
1. Identify all legal moves.
2. Evaluate immediate winning moves.
3. Evaluate immediate opponent threats.
4. Compare the strategic value of the remaining moves.
5. Select the strongest legal move.

Play strategically, prioritize winning, and never make a move without evaluating its consequences.
