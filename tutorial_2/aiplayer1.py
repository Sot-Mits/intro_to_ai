import numpy as np
import math

#Constants, they were there often so I decided to remove them instead of having them as magic numbers
ROW_COUNT = 6
COLUMN_COUNT = 7
DEPTH = 5 #Works better at different depths depending on the opponent - idk why

''' Copy-Pasted from main file '''
def get_next_open_row(board, col):
	for r in range(ROW_COUNT):
		if board[r][col] == 0:
			return r

def drop_piece(board, row, col, piece):
	board[row][col] = piece

''' Original Code '''

#Kill me
#I tried to move it into a function but because of the double loop in fallback that turned out to be impractical
def winning_move(board, piece, last_row=None, last_col=None):
	if last_row is not None and last_col is not None:
		#Check around the last move for efficiency
		#Horizontal
		for c in range(max(0, last_col - 3), min(COLUMN_COUNT - 3, last_col + 1)):
			if board[last_row][c] == piece and board[last_row][c + 1] == piece and board[last_row][c + 2] == piece and board[last_row][c + 3] == piece:
				return True
		
		#Vertical (only need to check downward from the last move)
		if last_row >= 3:
			if board[last_row][last_col] == piece and board[last_row - 1][last_col] == piece and board[last_row - 2][last_col] == piece and board[last_row - 3][last_col] == piece:
				return True
		
		#Pos diagonal
		for c in range(max(0, last_col - 3), min(COLUMN_COUNT - 3, last_col + 1)):
			r = last_row - (last_col - c)
			if 0 <= r <= ROW_COUNT - 4:
				if board[r][c] == piece and board[r + 1][c + 1] == piece and board[r + 2][c + 2] == piece and board[r + 3][c + 3] == piece:
					return True
		
		#Neg diagonal
		for c in range(max(0, last_col - 3), min(COLUMN_COUNT - 3, last_col + 1)):
			r = last_row + (last_col - c)
			if 3 <= r < ROW_COUNT:
				if board[r][c] == piece and board[r - 1][c + 1] == piece and board[r - 2][c + 2] == piece and board[r - 3][c + 3] == piece:
					return True
		return False
	else:
		#Fallback to full board check if no last move provided
		#Check horizontal locations for win
		for c in range(COLUMN_COUNT - 3):
			for r in range(ROW_COUNT):
				if board[r][c] == piece and board[r][c + 1] == piece and board[r][c + 2] == piece and board[r][c + 3] == piece:
					return True
		#Check vertical locations for win
		for c in range(COLUMN_COUNT):
			for r in range(ROW_COUNT - 3):
				if board[r][c] == piece and board[r + 1][c] == piece and board[r + 2][c] == piece and board[r + 3][c] == piece:
					return True
		#Check positively sloped diagonals
		for c in range(COLUMN_COUNT - 3):
			for r in range(ROW_COUNT - 3):
				if board[r][c] == piece and board[r + 1][c + 1] == piece and board[r + 2][c + 2] == piece and board[r + 3][c + 3] == piece:
					return True
		#Check negatively sloped diagonals
		for c in range(COLUMN_COUNT - 3):
			for r in range(3, ROW_COUNT):
				if board[r][c] == piece and board[r - 1][c + 1] == piece and board[r - 2][c + 2] == piece and board[r - 3][c + 3] == piece:
					return True
		return False


def is_terminal_node(board):
	#Check if the game is over (win or draw)
	return winning_move(board, 1) or winning_move(board, 2) or len(get_valid_locations(board)) == 0

#Get all columns that can still accept a piece
def get_valid_locations(board):
	valid_locations = []
	for col in range(COLUMN_COUNT):
		if board[ROW_COUNT - 1][col] == 0:
			valid_locations.append(col)
	return valid_locations

#Heuristic evaluation of the board position
def heuristic(board, piece):
	score = 0
	opp_piece = 1 if piece == 2 else 2

	#Score center column (more valuable)
	center_array = [int(i) for i in list(board[:, COLUMN_COUNT//2])]
	center_count = center_array.count(piece)
	score += center_count * 6  #Increased center importance

	#Score horizontal
	for r in range(ROW_COUNT):
		row_array = [int(i) for i in list(board[r,:])]
		for c in range(COLUMN_COUNT - 3):
			window = row_array[c:c + 4]
			score += evaluate_window(window, piece, opp_piece)

	#Score vertical
	for c in range(COLUMN_COUNT):
		col_array = [int(i) for i in list(board[:,c])]
		for r in range(ROW_COUNT - 3):
			window = col_array[r:r + 4]
			score += evaluate_window(window, piece, opp_piece)

	#Score positive diagonals
	for r in range(ROW_COUNT - 3):
		for c in range(COLUMN_COUNT - 3):
			window = [board[r + i][c + i] for i in range(4)]
			score += evaluate_window(window, piece, opp_piece)

	#Score negative diagonals
	for r in range(3, ROW_COUNT):
		for c in range(COLUMN_COUNT - 3):
			window = [board[r - i][c + i] for i in range(4)]
			score += evaluate_window(window, piece, opp_piece)

	return score

#Improved evaluation function with better weights
def evaluate_window(window, piece, opp_piece):
	score = 0
	#Prioritize our own opportunities
	if window.count(piece) == 4:
		score += 1000  #Winning move
	elif window.count(piece) == 3 and window.count(0) == 1:
		score += 50    #Strong threat
	elif window.count(piece) == 2 and window.count(0) == 2:
		score += 5     #Potential threat
	
	#Block opponent's opportunities
	if window.count(opp_piece) == 3 and window.count(0) == 1:
		score -= 100   #Must block opponent's win
	elif window.count(opp_piece) == 2 and window.count(0) == 2:
		score -= 10 #Potential opponent threat
	
	return score

#Optimized this minimax with iterative deepening and move ordering
def minimax(board, depth, alpha, beta, maximizing, piece, last_move=None):
	valid_locations = get_valid_locations(board)
	is_terminal = is_terminal_node(board)
	opp_piece = 1 if piece == 2 else 2
	
	#First move optimization - always play center if available
	if np.count_nonzero(board) == 0 and COLUMN_COUNT//2 in valid_locations:
		return COLUMN_COUNT//2, 1000
	
	if depth == 0 or is_terminal:
		if is_terminal:
			if winning_move(board, piece):
				return (None, math.inf)
			elif winning_move(board, opp_piece):
				return (None, -math.inf)
			else:
				return (None, 0) #Draw
		else:
			return (None, heuristic(board, piece))
	
	#Move ordering - center columns first for better pruning
	valid_locations.sort(key=lambda x: abs(x - COLUMN_COUNT//2))
	
	if maximizing:
		value = -math.inf
		column = valid_locations[0]
		
		for col in valid_locations:
			row = get_next_open_row(board, col)
			if row == -1:
				continue
				
			b_copy = board.copy()
			drop_piece(b_copy, row, col, piece)
			new_score = minimax(b_copy, depth - 1, alpha, beta, False, piece, (row, col))[1]
			
			if new_score > value:
				value = new_score
				column = col
				
			alpha = max(alpha, value)
			if alpha >= beta:
				break
				
		return column, value
	else:
		value = math.inf
		column = valid_locations[0]
		
		for col in valid_locations:
			row = get_next_open_row(board, col)
			if row == -1:
				continue
				
			b_copy = board.copy()
			drop_piece(b_copy, row, col, opp_piece)
			new_score = minimax(b_copy, depth - 1, alpha, beta, True, piece, (row, col))[1]
			
			if new_score < value:
				value = new_score
				column = col
				
			beta = min(beta, value)
			if alpha >= beta:
				break
				
		return column, value

#Main
def aiplayer1(board):
	#Determine which player we are
	count1 = np.count_nonzero(board == 1)
	count2 = np.count_nonzero(board == 2)
	piece = 1 if count1 == count2 else 2
	
	#Use iterative deepening for better move selection
	best_col = -1
	best_score = -math.inf
	
	#Get valid moves and order them by center proximity
	valid_locations = get_valid_locations(board)
	if not valid_locations:
		return -1  #No valid moves
	
	#If we can win in one move, do it
	for col in valid_locations:
		row = get_next_open_row(board, col)
		if row == -1:
			continue
			
		temp_board = board.copy()
		drop_piece(temp_board, row, col, piece)
		if winning_move(temp_board, piece, row, col):
			return col
	
	#If opponent can win in one move, block it
	opp_piece = 1 if piece == 2 else 2
	for col in valid_locations:
		row = get_next_open_row(board, col)
		if row == -1:
			continue
			
		temp_board = board.copy()
		drop_piece(temp_board, row, col, opp_piece)
		if winning_move(temp_board, opp_piece, row, col):
			return col
	
	#I know the heuristic has the things above as well but I added the things above later, and I don't suffer from them being here
	#Otherwise, use minimax
	col, minimax_score = minimax(board, DEPTH, -math.inf, math.inf, True, piece)
	return col
