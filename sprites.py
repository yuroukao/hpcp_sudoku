import pygame
import copy
from settings import *
import solver

class Button:
    def __init__(self, text, x, y, w, h, font, color, hover_color, action=None):
        self.text = text
        self.rect = pygame.Rect(x, y, w, h)
        self.color = color
        self.hover_color = hover_color
        self.font = font
        self.action = action
        self.is_hovered = False
        self.scale = 1.0
    
    def draw(self, screen):
        current_color = self.hover_color if self.is_hovered else self.color
        target_scale = 1.05 if self.is_hovered else 1.0
        self.scale += (target_scale - self.scale) * 0.2

        w, h = int(self.rect.width * self.scale), int(self.rect.height * self.scale)
        draw_rect = pygame.Rect(0, 0, w, h)
        draw_rect.center = self.rect.center

        # 陰影
        shadow_rect = draw_rect.copy()
        shadow_rect.y += 5 
        pygame.draw.rect(screen, LIGHTGREY, shadow_rect, border_radius=15)

        # 本體,文字
        pygame.draw.rect(screen, current_color, draw_rect, border_radius=15)
        text_surf = self.font.render(self.text, True, WHITE)
        screen.blit(text_surf, text_surf.get_rect(center=draw_rect.center))

    def check_hover(self, mouse_pos):
        self.is_hovered = self.rect.collidepoint(mouse_pos)
        return self.is_hovered

    def is_clicked(self, event):
        return event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self.is_hovered

class Grid:
    def __init__(self, rows, cols, width, height):
        self.rows = rows
        self.cols = cols
        self.width = width
        self.height = height
        self.gap = self.width / 9
        
        self.board = solver.generate_board()
        self.original_board = copy.deepcopy(self.board)
        self.selected = None

    def place(self, val):
        if self.selected:
            row, col = self.selected
            if self.original_board[row][col] == 0:
                self.board[row][col] = val
                return self.check_mistake(row, col)
        return False
    
    def click(self, pos):
        if pos[0] < self.width and pos[1] < self.height:
            return (int(pos[1] // self.gap), int(pos[0] // self.gap))
        return None
        
    def select(self, row, col):
        self.selected = (row, col)

    def check_mistake(self, row, col):
        val = self.board[row][col]
        if val == 0: return False
        self.board[row][col] = 0
        is_valid = solver.is_valid(self.board, row, col, val)
        self.board[row][col] = val
        return not is_valid

    def is_finished(self):
        for i in range(self.rows):
            for j in range(self.cols):
                if self.board[i][j] == 0 or self.check_mistake(i, j):
                    return False
        return True

    def draw(self, win, font, drag_pos=None, hover_pos=None, drag_value=0):
        gap = self.gap

        if self.selected:
            sel_row, sel_col = self.selected
            sel_val = self.board[sel_row][sel_col]

            for i in range(self.rows):
                for j in range(self.cols):
                    rect = (j * gap, i * gap, gap, gap)
                    if sel_val != 0 and self.board[i][j] == sel_val:
                        pygame.draw.rect(win, NUM_HIGHLIGHT, rect)
                    elif (i == sel_row or j == sel_col or (i // 3 == sel_row // 3 and j // 3 == sel_col // 3)):
                        pygame.draw.rect(win, BG_HIGHLIGHT, rect)
            # 標記選取格
            pygame.draw.rect(win, BLUE, (sel_col * gap, sel_row * gap, gap, gap))

        # 2. 畫格線 (中層)
        for i in range(self.rows + 1):
            thickness = 4 if i % 3 == 0 else 1
            pygame.draw.line(win, BLACK, (0, i*gap), (self.width, i*gap), thickness)
            pygame.draw.line(win, BLACK, (i*gap, 0), (i*gap, self.height), thickness)

        # 3. 畫數字 (上層)
        for i in range(self.rows):
            for j in range(self.cols):
                val = self.board[i][j]
                
                # 拖曳時的預覽
                if hover_pos == (i, j) and drag_value != 0 and self.original_board[i][j] == 0:
                    text = font.render(str(drag_value), True, LIGHTGREY)
                    win.blit(text, (j * gap + (gap - text.get_width()) / 2, i * gap + (gap - text.get_height()) / 2))
                    continue
                
                # 被拖曳走的預覽
                if drag_pos == (i, j):
                    hr, hc = hover_pos if hover_pos else (0,0)
                    if hover_pos and self.board[hr][hc] != 0 and self.original_board[hr][hc] == 0:
                        text = font.render(str(self.board[hr][hc]), True, LIGHTGREY)
                        win.blit(text, (j * gap + (gap - text.get_width()) / 2, i * gap + (gap - text.get_height()) / 2))
                    continue

                # 畫實體數字
                if val != 0:
                    color = BLACK if self.original_board[i][j] != 0 else (DARKGREY if not self.check_mistake(i, j) else (255, 0, 0))
                    text = font.render(str(val), True, color)
                    win.blit(text, (j * gap + (gap - text.get_width()) / 2, i * gap + (gap - text.get_height()) / 2))