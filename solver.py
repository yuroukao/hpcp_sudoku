import random

def is_valid(board, row, col, num):
    # 1. 檢查同一列是否重複
    for y in range(9):
        if board[row][y] == num:
            return False

    # 2. 檢查同一行是否重複
    for x in range(9):
        if board[x][col] == num:
            return False

    # 3. 檢查 3x3 九宮格是否重複
    start_row = (row // 3) * 3
    start_col = (col // 3) * 3
    for i in range(3):
        for j in range(3):
            if board[start_row + i][start_col + j] == num:
                return False

    return True

def solve(board):

    find = find_best_empty(board)
    if not find:
        return True # 找不到空格，代表解完了
    else:
        row, col = find

    for i in range(1, 10): # 嘗試 1 到 9
        if is_valid(board, row, col, i):
            board[row][col] = i # 試著填入

            if solve(board): # 遞迴呼叫下一格
                return True

            board[row][col] = 0 # 失敗了，重置為 0 (回溯)

    return False

def get_possible_count(board, row, col):
    
    count = 0
    for num in range(1, 10):
        if is_valid(board, row, col, num):
            count += 1
    return count

def find_best_empty(board):

    min_options = 10  # 初始值設為比 9 大
    best_cell = None

    for i in range(9):
        for j in range(9):
            if board[i][j] == 0:
                # 計算這個空格有幾個合法選擇
                options = get_possible_count(board, i, j)
                
                # 如果只有 1 種選擇，那是最好的，直接回傳
                if options == 1:
                    return (i, j)
                
                # 否則記錄下來，找最小的
                if options < min_options:
                    min_options = options
                    best_cell = (i, j)
                    
    return best_cell

def generate_board():

    board = [[0 for _ in range(9)] for _ in range(9)]

    # 2. 隨機填入對角線的三個 3x3 九宮格 (因為這三個互相不影響)
    for i in range(0, 9, 3):
        nums = [1, 2, 3, 4, 5, 6, 7, 8, 9]
        random.shuffle(nums)
        for r in range(3):
            for c in range(3):
                board[i + r][i + c] = nums.pop()

    # 3. 使用 solve() 填滿剩下的格子 (這時候 board 是一個完整的解答)
    solve(board)

    # 4. 隨機挖空
    attempts = 40
    while attempts > 0:
        row = random.randint(0, 8)
        col = random.randint(0, 8)
        if board[row][col] != 0:
            board[row][col] = 0
            attempts -= 1
            
    return board