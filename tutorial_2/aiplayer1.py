import numpy as np
import math

''' Copy-Pasted from main file '''
def get_next_open_row(board, col):
	for r in range(ROW_COUNT):
		if board[r][col] == 0:
			return r

def drop_piece(board, row, col, piece):
	board[row][col] = piece

''' Original Code '''

def winning_move(board, piece, last_row=None, last_col=None):

def is_terminal_node(board):

def get_valid_locations(board):

def heuristic(board, piece):

def evaluate_window(window, piece, opp_piece):

def minimax(board, depth, alpha, beta, maximizing, piece, last_move=None):
	valid_locations = get_valid_locations(board)
	is_terminal = is_terminal_node(board)
	opp_piece = 1 if piece == 2 else 2
	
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

def aiplayer1(board):
	#Determine which player we are
	count1 = np.count_nonzero(board == 1)
	count2 = np.count_nonzero(board == 2)
	piece = 1 if count1 == count2 else 2
	
	best_col = -1
	best_score = -math.inf
	
	#Get valid moves and order them by center proximity
	valid_locations = get_valid_locations(board)
	if not valid_locations:
		return -1
	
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
	
	col, minimax_score = minimax(board, DEPTH, -math.inf, math.inf, True, piece)
	return col
