import tkinter as tk
from tkinter import messagebox

# -------------------------
# Data puzzle & solution
# 0 = cell kosong (untuk user isi)
# -------------------------
PUZZLE = [
    [5, 3, 0, 0, 7, 0, 0, 0, 0],
    [6, 0, 0, 1, 9, 5, 0, 0, 0],
    [0, 9, 8, 0, 0, 0, 0, 6, 0],

    [8, 0, 0, 0, 6, 0, 0, 0, 3],
    [4, 0, 0, 8, 0, 3, 0, 0, 1],
    [7, 0, 0, 0, 2, 0, 0, 0, 6],

    [0, 6, 0, 0, 0, 0, 2, 8, 0],
    [0, 0, 0, 4, 1, 9, 0, 0, 5],
    [0, 0, 0, 0, 8, 0, 0, 7, 9],
]

SOLUTION = [
    [5, 3, 4, 6, 7, 8, 9, 1, 2],
    [6, 7, 2, 1, 9, 5, 3, 4, 8],
    [1, 9, 8, 3, 4, 2, 5, 6, 7],

    [8, 5, 9, 7, 6, 1, 4, 2, 3],
    [4, 2, 6, 8, 5, 3, 7, 9, 1],
    [7, 1, 3, 9, 2, 4, 8, 5, 6],

    [9, 6, 1, 5, 3, 7, 2, 8, 4],
    [2, 8, 7, 4, 1, 9, 6, 3, 5],
    [3, 4, 5, 2, 8, 6, 1, 7, 9],
]


class SudokuGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Sudoku Tkinter by Faizul + ChatGPT")

        self.cells = [[None for _ in range(9)] for _ in range(9)]

        self.create_grid()
        self.create_buttons()

    def create_grid(self):
        frame = tk.Frame(self.root, padx=10, pady=10)
        frame.grid(row=0, column=0)

        for r in range(9):
            for c in range(9):
                value = PUZZLE[r][c]
                # Nak bezakan block 3x3, kita guna border tebal sikit
                bd = 1
                if r in (2, 5):
                    bd = 3
                if c in (2, 5):
                    bd = max(bd, 3)

                if value != 0:
                    # Cell fixed (tak boleh edit)
                    label = tk.Label(
                        frame,
                        text=str(value),
                        width=2,
                        height=1,
                        font=("Helvetica", 18),
                        borderwidth=bd,
                        relief="solid",
                        bg="#dddddd"
                    )
                    label.grid(row=r, column=c, padx=1, pady=1, ipadx=5, ipady=5)
                    self.cells[r][c] = label
                else:
                    # Cell user isi
                    entry = tk.Entry(
                        frame,
                        width=2,
                        font=("Helvetica", 18),
                        justify="center",
                        borderwidth=bd,
                        relief="solid"
                    )
                    entry.grid(row=r, column=c, padx=1, pady=1, ipadx=5, ipady=5)
                    self.cells[r][c] = entry

    def create_buttons(self):
        btn_frame = tk.Frame(self.root, pady=10)
        btn_frame.grid(row=1, column=0)

        btn_check = tk.Button(btn_frame, text="Check", command=self.check_solution)
        btn_check.grid(row=0, column=0, padx=5)

        btn_solve = tk.Button(btn_frame, text="Solve", command=self.solve_all)
        btn_solve.grid(row=0, column=1, padx=5)

        btn_clear = tk.Button(btn_frame, text="Clear", command=self.clear_user_cells)
        btn_clear.grid(row=0, column=2, padx=5)

    def get_current_board(self):
        """Baca semua cell dan pulangkan sebagai 2D list (int / 0 kalau kosong)."""
        board = [[0 for _ in range(9)] for _ in range(9)]

        for r in range(9):
            for c in range(9):
                if isinstance(self.cells[r][c], tk.Label):
                    # fixed cell
                    board[r][c] = PUZZLE[r][c]
                else:
                    text = self.cells[r][c].get().strip()
                    if text == "":
                        board[r][c] = 0
                    else:
                        if not text.isdigit():
                            board[r][c] = 0
                        else:
                            board[r][c] = int(text)
        return board

    def check_solution(self):
        board = self.get_current_board()
        incorrect_cells = []
        empty_found = False

        # Reset background untuk cell entry
        for r in range(9):
            for c in range(9):
                if isinstance(self.cells[r][c], tk.Entry):
                    self.cells[r][c].config(bg="white")

        for r in range(9):
            for c in range(9):
                user_val = board[r][c]
                sol_val = SOLUTION[r][c]
                if user_val == 0:
                    empty_found = True
                elif user_val != sol_val:
                    incorrect_cells.append((r, c))

        # Highlight cell salah
        for (r, c) in incorrect_cells:
            if isinstance(self.cells[r][c], tk.Entry):
                self.cells[r][c].config(bg="#ffaaaa")  # merah lembut

        if incorrect_cells:
            messagebox.showwarning("Sudoku", "Ada nombor yang salah. Cuba lagi!")
        else:
            if empty_found:
                messagebox.showinfo("Sudoku", "Setakat ni betul, tapi masih ada kosong.")
            else:
                messagebox.showinfo("Sudoku", "Tahniah! Semua jawapan betul 🎉")

    def solve_all(self):
        """Isi semua cell ikut SOLUTION."""
        for r in range(9):
            for c in range(9):
                val = SOLUTION[r][c]
                if isinstance(self.cells[r][c], tk.Entry):
                    self.cells[r][c].delete(0, tk.END)
                    self.cells[r][c].insert(0, str(val))
                    self.cells[r][c].config(bg="#ddffdd")  # hijau lembut

    def clear_user_cells(self):
        """Kosongkan semua cell yang boleh ubah."""
        for r in range(9):
            for c in range(9):
                if isinstance(self.cells[r][c], tk.Entry):
                    self.cells[r][c].delete(0, tk.END)
                    self.cells[r][c].config(bg="white")


if __name__ == "__main__":
    root = tk.Tk()
    app = SudokuGUI(root)
    root.mainloop()
