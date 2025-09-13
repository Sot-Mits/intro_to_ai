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

def aiplayer1(board):
