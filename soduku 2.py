import tkinter as tk
from tkinter import messagebox
import random
import copy
import time
import json
import os

# ----------------------------
# Sudoku Generator (sama seperti sebelum)
# ----------------------------
def is_safe(board,row,col,num):
    if num in board[row]: return False
    if num in (board[r][col] for r in range(9)): return False
    start_row,start_col=3*(row//3),3*(col//3)
    for r in range(start_row,start_row+3):
        for c in range(start_col,start_col+3):
            if board[r][c]==num: return False
    return True

def check_board_full(board):
    return all(all(cell!=0 for cell in row) for row in board)

def fill_board(board):
    numbers=list(range(1,10))
    for row in range(9):
        for col in range(9):
            if board[row][col]==0:
                random.shuffle(numbers)
                for num in numbers:
                    if is_safe(board,row,col,num):
                        board[row][col]=num
                        if check_board_full(board) or fill_board(board):
                            return True
                        board[row][col]=0
                return False
    return True

def generate_full_board():
    board=[[0]*9 for _ in range(9)]
    fill_board(board)
    return board

def remove_cells(board,difficulty="medium"):
    levels={"easy":40,"medium":50,"hard":60}
    squares_to_remove=levels.get(difficulty,50)
    puzzle=copy.deepcopy(board)
    removed=0
    while removed<squares_to_remove:
        row,col=random.randint(0,8),random.randint(0,8)
        if puzzle[row][col]!=0:
            puzzle[row][col]=0
            removed+=1
    return puzzle

def new_sudoku(difficulty="medium"):
    solution=generate_full_board()
    puzzle=remove_cells(solution,difficulty)
    return puzzle,solution

# ----------------------------
# Sudoku GUI with 3x3 Layout + Timer & Score
# ----------------------------
class SudokuGUI:
    def __init__(self, root):
        self.root=root
        self.root.title("Sudoku 9x9 with 3x3 Blocks")
        self.difficulty_var=tk.StringVar(value="medium")
        self.cells=[[None]*9 for _ in range(9)]
        self.fixed=[[False]*9 for _ in range(9)]
        self.puzzle=None
        self.solution=None

        # Timer
        self.start_time=None
        self.running=False
        self.timer_label=tk.Label(root,text="Time: 00:00",font=("Helvetica",14))
        self.timer_label.grid(row=0,column=0,columnspan=3,pady=5)

        # High score
        self.score_file="sudoku_score.json"
        self.best_score=self.load_best_score()

        # Grid frame
        self.grid_frame=tk.Frame(root,padx=10,pady=10)
        self.grid_frame.grid(row=1,column=0,columnspan=3)

        self.create_top_controls()
        self.create_grid()
        self.create_bottom_buttons()
        self.load_new_game()

    # --------------------
    def create_top_controls(self):
        top_frame=tk.Frame(self.root,pady=5)
        top_frame.grid(row=2,column=0,columnspan=3)
        tk.Label(top_frame,text="Difficulty:").grid(row=0,column=0,padx=5)
        diff_menu=tk.OptionMenu(top_frame,self.difficulty_var,"easy","medium","hard")
        diff_menu.grid(row=0,column=1,padx=5)
        btn_new=tk.Button(top_frame,text="New Game",command=self.load_new_game)
        btn_new.grid(row=0,column=2,padx=5)

    def create_grid(self):
        """Bina 9x9 grid dengan 3x3 blocks jelas"""
        for r in range(9):
            for c in range(9):
                # Border tebal untuk sempadan 3x3
                top=2 if r%3==0 else 1
                left=2 if c%3==0 else 1
                bottom=2 if r==8 else 1
                right=2 if c==8 else 1
                e=tk.Entry(self.grid_frame,width=2,font=("Helvetica",18),justify="center",
                           bd=1,relief="solid")
                e.grid(row=r,column=c,padx=(0 if c%3!=0 else 3), pady=(0 if r%3!=0 else 3), ipadx=5,ipady=5)
                # simpan reference
                self.cells[r][c]=e

    def create_bottom_buttons(self):
        bottom_frame=tk.Frame(self.root,pady=10)
        bottom_frame.grid(row=3,column=0,columnspan=3)
        tk.Button(bottom_frame,text="Check",width=10,command=self.check_solution).grid(row=0,column=0,padx=5)
        tk.Button(bottom_frame,text="Solve",width=10,command=self.solve_all).grid(row=0,column=1,padx=5)
        tk.Button(bottom_frame,text="Clear",width=10,command=self.clear_user_cells).grid(row=0,column=2,padx=5)

    # --------------------
    def load_new_game(self):
        difficulty=self.difficulty_var.get()
        self.puzzle,self.solution=new_sudoku(difficulty)
        for r in range(9):
            for c in range(9):
                val=self.puzzle[r][c]
                cell=self.cells[r][c]
                cell.config(state="normal")
                cell.delete(0,tk.END)
                if val!=0:
                    cell.insert(0,str(val))
                    cell.config(state="readonly",disabledforeground="black",bg="#dddddd")
                    self.fixed[r][c]=True
                else:
                    cell.config(bg="white")
                    self.fixed[r][c]=False
        # Start timer
        self.start_time=time.time()
        self.running=True
        self.update_timer()

    def get_current_board(self):
        board=[[0]*9 for _ in range(9)]
        for r in range(9):
            for c in range(9):
                text=self.cells[r][c].get().strip()
                if text.isdigit(): board[r][c]=int(text)
        return board

    def reset_entry_colors(self):
        for r in range(9):
            for c in range(9):
                cell=self.cells[r][c]
                if self.fixed[r][c]: cell.config(bg="#dddddd")
                else: cell.config(bg="white")

    def check_solution(self):
        if self.solution is None: return
        board=self.get_current_board()
        self.reset_entry_colors()
        incorrect=[]
        empty_found=False
        for r in range(9):
            for c in range(9):
                if board[r][c]==0: empty_found=True
                elif board[r][c]!=self.solution[r][c]: incorrect.append((r,c))
        for (r,c) in incorrect:
            if not self.fixed[r][c]: self.cells[r][c].config(bg="#ffaaaa")
        if incorrect:
            messagebox.showwarning("Sudoku","Ada nombor yang salah. Cuba lagi!")
        else:
            if empty_found:
                messagebox.showinfo("Sudoku","Betul setakat ni, tapi masih ada cell kosong.")
            else:
                self.running=False
                time_taken=int(time.time()-self.start_time)
                messagebox.showinfo("Sudoku",f"Tahniah! Semua jawapan betul 🎉\nMasa: {time_taken} saat")
                self.update_best_score(time_taken)

    def solve_all(self):
        if self.solution is None: return
        for r in range(9):
            for c in range(9):
                cell=self.cells[r][c]
                cell.config(state="normal")
                cell.delete(0,tk.END)
                cell.insert(0,str(self.solution[r][c]))
                if self.fixed[r][c]: cell.config(state="readonly",disabledforeground="black",bg="#dddddd")
                else: cell.config(bg="#ddffdd")
        self.running=False

    def clear_user_cells(self):
        for r in range(9):
            for c in range(9):
                if not self.fixed[r][c]:
                    cell=self.cells[r][c]
                    cell.config(state="normal")
                    cell.delete(0,tk.END)
                    cell.config(bg="white")

    # Timer
    def update_timer(self):
        if self.running:
            elapsed=int(time.time()-self.start_time)
            minutes=elapsed//60
            seconds=elapsed%60
            self.timer_label.config(text=f"Time: {minutes:02d}:{seconds:02d}")
            self.root.after(1000,self.update_timer)

    # Best score
    def load_best_score(self):
        if os.path.exists(self.score_file):
            try:
                with open(self.score_file,"r") as f:
                    data=json.load(f)
                return data.get("best_time",None)
            except: return None
        return None

    def update_best_score(self,time_taken):
        if self.best_score is None or time_taken<self.best_score:
            self.best_score=time_taken
            with open(self.score_file,"w") as f:
                json.dump({"best_time":time_taken},f)
            messagebox.showinfo("Sudoku","New Record! 🎉 Masa terpantas diperbaharui.")
        else:
            if self.best_score:
                messagebox.showinfo("Sudoku",f"Rekod terbaik: {self.best_score} saat")


if __name__=="__main__":
    root=tk.Tk()
    app=SudokuGUI(root)
    root.mainloop()
