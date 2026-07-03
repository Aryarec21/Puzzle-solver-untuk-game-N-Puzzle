"""
=============================================================
  8-PUZZLE GAME — MODERN PREMIUM UI (Pygame + DFS) - HYBRID CONTROLS
  Desain: Orange & Navy Blue Theme dengan Clean Vector Controls
  Kontrol: Klik/Tap Ubin Langsung + Keyboard (WASD) + D-Pad Vector
=============================================================
"""

import pygame
import sys
import random
import time

# ──────────────────────────────────────────────────────────
#  KONSTANTA & WARNA INTERNASIONAL (PREMIUM PALETTE)
# ──────────────────────────────────────────────────────────
WIN_W, WIN_H = 440, 600          # Ukuran jendela lebih proporsional
GRID_PX     = 360                 # Area grid diperbesar sedikit
TILE        = GRID_PX // 3       # Ukuran ubin pas 120px
N           = 3
GOAL = (1, 2, 3, 4, 5, 6, 7, 8, 0)

# ── Palet warna Orange & Navy ─────────────────────────────
BG          = ( 11,  22,  44)    # Rich Deep Navy
PANEL_BG    = ( 22,  38,  70)    # Soft Navy Medium
GRID_BG     = ( 18,  30,  58)    # Dark Navy Slate

ORANGE_MAIN = (255, 107,  53)    # Bright Coral Orange
ORANGE_LIGHT= (255, 147,  95)    # Pastel Orange Highlight
ORANGE_DARK = (210,  75,  25)    # Terracotta Border
ORANGE_GLOW = (255, 185, 130)    # Glossy Top Layer
TILE_MOVE   = ORANGE_LIGHT       # Warna ubin yang baru bergerak (Highlight)

WHITE       = (255, 255, 255)
GRAY_LIGHT  = (210, 218, 230)
GRAY_DARK   = (100, 116, 139)
GOLD        = (255, 210,  40)
TEXT_GREEN  = ( 74, 222, 128)    # Modern Neon Green

# Warna Tombol Aksi Utama
GREEN_BTN   = ( 34, 197,  94)
RED_BTN     = (239,  68,  68)
BLUE_ACCENT = ( 59, 130, 246)
BTN_DISABLE = ( 51,  65,  85)

DIRS = {
    'UP':    (-1,  0),
    'DOWN':  ( 1,  0),
    'LEFT':  ( 0, -1),
    'RIGHT': ( 0,  1),
}

# ──────────────────────────────────────────────────────────
#  CLASS PUZZLEGAME
# ──────────────────────────────────────────────────────────
class PuzzleGame:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIN_W, WIN_H))
        pygame.display.set_caption("8-Puzzle Solvers | Premium UI Edition")
        self.clock = pygame.time.Clock()

        # Inisialisasi Font Sistem Anti-Alias
        self.fnt_tile   = pygame.font.SysFont("Arial", 42, bold=True)
        self.fnt_btn    = pygame.font.SysFont("Arial", 18, bold=True)
        self.fnt_status = pygame.font.SysFont("Arial", 15, bold=True)
        self.fnt_small  = pygame.font.SysFont("Arial", 13, bold=False)

        # State
        self.board = list(GOAL)
        self.solving       = False
        self.solution_seq  = []
        self.highlighted   = -1

        # Statistik
        self.move_count    = 0
        self.nodes_exp     = 0
        self.depth_solution= 0
        self.exec_time     = 0.0

        # Pesan Status
        self.status_msg    = "SISTEM SIAP"
        self.sub_msg       = "Tekan Shuffle untuk mengacak papan secara aman."

        # ── RE-LAYOUT POSISI ELEMEN UI ──────────────────────────
        self.grid_x = (WIN_W - GRID_PX) // 2
        self.grid_y = 25

        # Tombol Aksi Utama (Bawah Layar)
        self.btn_shuffle = pygame.Rect(self.grid_x, 410, 170, 42)
        self.btn_solve   = pygame.Rect(self.grid_x + 190, 410, 170, 42)

        # Penempatan D-Pad Kontroler Vektor
        cx, cy = 345, 525
        b_sz = 34
        self.btn_up    = pygame.Rect(cx - b_sz//2, cy - b_sz - 4, b_sz, b_sz)
        self.btn_down  = pygame.Rect(cx - b_sz//2, cy + 4, b_sz, b_sz)
        self.btn_left  = pygame.Rect(cx - b_sz - 4, cy - b_sz//2, b_sz, b_sz)
        self.btn_right = pygame.Rect(cx + 4, cy - b_sz//2, b_sz, b_sz)

        self.depth_limit = 50
        self.anim_delay  = 220
        self._last_step  = 0

        self.shuffle_board()

    @staticmethod
    def blank_pos(board):
        return divmod(list(board).index(0), N)

    def shuffle_board(self):
        """Acak papan menggunakan metode random walk terukur."""
        board = list(GOAL)
        steps = 15
        last_dir = None
        for _ in range(steps):
            valid_moves = []
            for d in DIRS:
                if (last_dir == 'UP' and d == 'DOWN') or (last_dir == 'DOWN' and d == 'UP') or \
                   (last_dir == 'LEFT' and d == 'RIGHT') or (last_dir == 'RIGHT' and d == 'LEFT'):
                    continue
                next_b = self.apply_move(board, d)
                if next_b is not None: valid_moves.append((next_b, d))
            if valid_moves:
                board, last_dir = random.choice(valid_moves)

        self.board         = board
        self.solution_seq  = []
        self.solving       = False
        self.highlighted   = -1
        self.move_count    = 0
        self.nodes_exp     = 0
        self.depth_solution= 0
        self.exec_time     = 0.0
        self.status_msg    = "PAPAN BERHASIL DIACAK"
        self.sub_msg       = "Gunakan keyboard panah/WASD atau tombol kontrol interaktif."

    def apply_move(self, board, direction):
        board = list(board)
        br, bc = self.blank_pos(board)
        dr, dc = DIRS[direction]
        nr, nc = br + dr, bc + dc
        if not (0 <= nr < N and 0 <= nc < N): return None
        bi, ti = br*N + bc, nr*N + nc
        board[bi], board[ti] = board[ti], board[bi]
        return board

    def move_player(self, direction):
        if self.solving: return
        result = self.apply_move(self.board, direction)
        if result is not None:
            blank_before = self.blank_pos(self.board)
            self.board = result
            self.move_count += 1
            self.highlighted = blank_before[0]*N + blank_before[1]
            if tuple(self.board) == GOAL:
                self.status_msg = "PUZZLE SELESAI!"
                self.sub_msg = f"Anda menyelesaikannya secara manual dalam {self.move_count} langkah."

    def check_tile_click(self, mouse_pos):
        """Mendeteksi ubin mana yang di-klik dan menggesernya secara otomatis."""
        mx, my = mouse_pos
        # Pastikan klik berada di dalam area grid utama
        if self.grid_x <= mx < self.grid_x + GRID_PX and self.grid_y <= my < self.grid_y + GRID_PX:
            col = (mx - self.grid_x) // TILE
            row = (my - self.grid_y) // TILE

            if 0 <= row < N and 0 <= col < N:
                br, bc = self.blank_pos(self.board)

                # Cek relasi posisi matriks ubin yang di-klik terhadap kotak kosong (0)
                if row == br - 1 and col == bc:   # Ubin di atas kotak kosong (Ubin turun, Kotak kosong naik)
                    self.move_player('UP')
                elif row == br + 1 and col == bc: # Ubin di bawah kotak kosong (Ubin naik, Kotak kosong turun)
                    self.move_player('DOWN')
                elif row == br and col == bc - 1: # Ubin di kiri kotak kosong (Ubin kanan, Kotak kosong kiri)
                    self.move_player('LEFT')
                elif row == br and col == bc + 1: # Ubin di kanan kotak kosong (Ubin kiri, Kotak kosong kanan)
                    self.move_player('RIGHT')

    def dfs_solver(self, start):
        visited = set()
        self.nodes_exp = 0
        start_time = time.time()
        sys.setrecursionlimit(10000)

        def dfs(state, path, depth):
            self.nodes_exp += 1
            if state == GOAL:
                self.depth_solution = depth
                return path
            if depth >= self.depth_limit: return None

            for direction in ['UP', 'DOWN', 'LEFT', 'RIGHT']:
                new_board = self.apply_move(state, direction)
                if new_board is None: continue
                new_state = tuple(new_board)
                if new_state in visited: continue

                visited.add(new_state)
                result = dfs(new_state, path + [direction], depth + 1)
                if result is not None: return result
                visited.remove(new_state)
            return None

        visited.add(start)
        solution = dfs(start, [], 0)
        self.exec_time = time.time() - start_time
        return solution if solution is not None else []

    def start_solver(self):
        if self.solving: return
        if tuple(self.board) == GOAL:
            self.status_msg = "ALGORITMA BERHENTI"
            self.sub_msg = "Papan sudah berada pada target posisi Goal State."
            return

        self.status_msg = "MENGEKSEKUSI DFS SOLVER..."
        self.sub_msg = "Harap tunggu, proses graph-search rekursif sedang berjalan."
        self.render()
        pygame.display.flip()
        pygame.event.pump()

        moves = self.dfs_solver(tuple(self.board))
        if moves:
            self.solution_seq = moves
            self.solving = True
            self.move_count = 0
            self.status_msg = "SOLUSI BERHASIL DITEMUKAN!"
            self.sub_msg = f"DFS berhasil memetakan jalur penyelesaian sepanjang {len(moves)} langkah."
        else:
            self.status_msg = "PENCARIAN GAGAL"
            self.sub_msg = f"Solusi tidak terjangkau pada limit kedalaman {self.depth_limit} tingkat."

    def draw_tile(self, value, row, col):
        x = self.grid_x + col * TILE + 5
        y = self.grid_y + row * TILE + 5
        size = TILE - 10
        rect = pygame.Rect(x, y, size, size)
        idx = row*N + col

        if value == 0:
            pygame.draw.rect(self.screen, GRID_BG, rect, border_radius=10)
        else:
            color = TILE_MOVE if idx == self.highlighted else ORANGE_MAIN
            pygame.draw.rect(self.screen, (0, 0, 0, 70), rect.move(0, 3), border_radius=10)
            pygame.draw.rect(self.screen, color, rect, border_radius=10)
            pygame.draw.rect(self.screen, ORANGE_DARK, rect, 2, border_radius=10)
            glow = pygame.Rect(x + 4, y + 4, size - 8, size // 3)
            pygame.draw.rect(self.screen, ORANGE_GLOW, glow, border_radius=6)
            surf = self.fnt_tile.render(str(value), True, WHITE)
            self.screen.blit(surf, surf.get_rect(center=rect.center))

    def draw_vector_arrow(self, rect, direction, is_disabled=False):
        mouse = pygame.mouse.get_pos()
        is_hover = rect.collidepoint(mouse) and not is_disabled
        bg_clr = (80, 150, 255) if is_hover else (BLUE_ACCENT if not is_disabled else BTN_DISABLE)
        pygame.draw.rect(self.screen, bg_clr, rect, border_radius=6)
        pygame.draw.rect(self.screen, WHITE, rect, 1, border_radius=6)

        pad = 10
        cx, cy = rect.centerx, rect.centery
        if direction == 'UP':
            points = [(cx, rect.top + pad), (rect.left + pad, rect.bottom - pad), (rect.right - pad, rect.bottom - pad)]
        elif direction == 'DOWN':
            points = [(cx, rect.bottom - pad), (rect.left + pad, rect.top + pad), (rect.right - pad, rect.top + pad)]
        elif direction == 'LEFT':
            points = [(rect.left + pad, cy), (rect.right - pad, rect.top + pad), (rect.right - pad, rect.bottom - pad)]
        elif direction == 'RIGHT':
            points = [(rect.right - pad, cy), (rect.left + pad, rect.top + pad), (rect.left + pad, rect.bottom - pad)]

        pygame.draw.polygon(self.screen, WHITE, points)

    def draw_action_button(self, rect, label, color, is_disabled=False):
        mouse = pygame.mouse.get_pos()
        if is_disabled:
            c = BTN_DISABLE
        elif rect.collidepoint(mouse):
            c = tuple(min(v + 30, 255) for v in color)
        else:
            c = color

        pygame.draw.rect(self.screen, c, rect, border_radius=8)
        pygame.draw.rect(self.screen, WHITE, rect, 1, border_radius=8)
        surf = self.fnt_btn.render(label, True, WHITE if not is_disabled else GRAY_LIGHT)
        self.screen.blit(surf, surf.get_rect(center=rect.center))

    def render(self):
        self.screen.fill(BG)
        grid_border = pygame.Rect(self.grid_x, self.grid_y, GRID_PX, GRID_PX)
        pygame.draw.rect(self.screen, PANEL_BG, grid_border, border_radius=12)
        pygame.draw.rect(self.screen, PANEL_BG, grid_border, 4, border_radius=12)

        for idx, val in enumerate(self.board):
            r, c = divmod(idx, N)
            self.draw_tile(val, r, c)

        self.draw_action_button(self.btn_shuffle, "SHUFFLE BOARD", GREEN_BTN, is_disabled=self.solving)
        self.draw_action_button(self.btn_solve, "RUN DFS SOLVER", RED_BTN, is_disabled=self.solving)

        panel_stat = pygame.Rect(self.grid_x, 465, 235, 110)
        pygame.draw.rect(self.screen, PANEL_BG, panel_stat, border_radius=10)
        pygame.draw.rect(self.screen, (40, 60, 100), panel_stat, 2, border_radius=10)

        color_status = GOLD if "SUKSES" in self.status_msg or "SELESAI" in self.status_msg else WHITE
        lbl_status = self.fnt_status.render(self.status_msg, True, color_status)
        self.screen.blit(lbl_status, (panel_stat.left + 12, panel_stat.top + 10))

        m_step = self.fnt_small.render(f"Eksekusi Langkah : {self.move_count} iterasi", True, TEXT_GREEN)
        m_node = self.fnt_small.render(f"Node Diekspansi  : {self.nodes_exp:,} state", True, GRAY_LIGHT)
        m_time = self.fnt_small.render(f"Waktu Komputasi : {self.exec_time:.4f} detik", True, GRAY_LIGHT)
        m_depth = self.fnt_small.render(f"Kedalaman Node   : {self.depth_solution} tingkat", True, GRAY_LIGHT)

        self.screen.blit(m_step, (panel_stat.left + 12, panel_stat.top + 32))
        self.screen.blit(m_node, (panel_stat.left + 12, panel_stat.top + 50))
        self.screen.blit(m_time, (panel_stat.left + 12, panel_stat.top + 68))
        self.screen.blit(m_depth, (panel_stat.left + 12, panel_stat.top + 86))

        self.draw_vector_arrow(self.btn_up, 'UP', is_disabled=self.solving)
        self.draw_vector_arrow(self.btn_down, 'DOWN', is_disabled=self.solving)
        self.draw_vector_arrow(self.btn_left, 'LEFT', is_disabled=self.solving)
        self.draw_vector_arrow(self.btn_right, 'RIGHT', is_disabled=self.solving)

        if tuple(self.board) == GOAL and not self.solving:
            overlay = pygame.Surface((GRID_PX - 20, 45), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 200))
            self.screen.blit(overlay, (self.grid_x + 10, self.grid_y + GRID_PX//2 - 22))
            banner = self.fnt_btn.render("GOAL STATE TERPRIORITAS!", True, GOLD)
            self.screen.blit(banner, banner.get_rect(center=(WIN_W//2, self.grid_y + GRID_PX//2)))

    def run(self):
        while True:
            now = pygame.time.get_ticks()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if event.type == pygame.KEYDOWN and not self.solving:
                    key_map = {
                        pygame.K_UP: 'UP', pygame.K_DOWN: 'DOWN',
                        pygame.K_LEFT: 'LEFT', pygame.K_RIGHT: 'RIGHT',
                        pygame.K_w: 'UP', pygame.K_s: 'DOWN',
                        pygame.K_a: 'LEFT', pygame.K_d: 'RIGHT',
                    }
                    if event.key in key_map: self.move_player(key_map[event.key])

                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if not self.solving:
                        # 1. Cek deteksi Tap Ubin Langsung
                        self.check_tile_click(event.pos)

                        # 2. Cek Deteksi Klik Tombol Analog / Fungsional
                        if self.btn_up.collidepoint(event.pos): self.move_player('UP')
                        elif self.btn_down.collidepoint(event.pos): self.move_player('DOWN')
                        elif self.btn_left.collidepoint(event.pos): self.move_player('LEFT')
                        elif self.btn_right.collidepoint(event.pos): self.move_player('RIGHT')
                        elif self.btn_shuffle.collidepoint(event.pos): self.shuffle_board()
                        elif self.btn_solve.collidepoint(event.pos): self.start_solver()

            if self.solving and self.solution_seq:
                if now - self._last_step >= self.anim_delay:
                    direction = self.solution_seq.pop(0)
                    br, bc = self.blank_pos(self.board)
                    dr, dc = DIRS[direction]
                    self.highlighted = (br + dr)*N + (bc + dc)

                    result = self.apply_move(self.board, direction)
                    if result:
                        self.board = result
                        self.move_count += 1
                    self._last_step = now

            elif self.solving and not self.solution_seq:
                self.solving = False
                self.highlighted = -1

            self.render()
            pygame.display.flip()
            self.clock.tick(60)

if __name__ == "__main__":
    game = PuzzleGame()
    game.run()