import sys
import tkinter as tk
from tkinter import filedialog, messagebox
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from steropy_viewer.table_viewer import Table_viewer, table_unit
from steropy_viewer.canvas_viewer import Canvas_viewer

class Main_viewer(Table_viewer, Canvas_viewer):
    def __init__(self):
        Table_viewer.__init__(self)
        Canvas_viewer.__init__(self)
        
        self.main_viewer = tk.Tk()
        self.main_viewer.title('viewer')
        self.main_viewer.geometry("600x600+50+50")
        self.load_data()

        self.main_menubar = tk.Menu(self.main_viewer)
        
        self.main_filemenu = tk.Menu(self.main_menubar, tearoff=0)
        self.main_filemenu.add_command(label="View table", command=self.view_table)
        self.main_menubar.add_cascade(label="File", menu=self.main_filemenu)
        
        self.canvas_setting(self.main_viewer, self.main_menubar)      
        
        self.main_viewer.config(menu=self.main_menubar)
        self.main_viewer.bind("<Configure>", self.on_mainview_resized)
        
        self.main_viewer.mainloop()
        
        
    def load_data(self):
        pos_path = filedialog.askopenfilename(
            parent=self.main_viewer,
            title='Select bin position table (CID, bin_x/x, bin_y/y)',
            filetypes=[('Table', '*.csv *.xlsx *.xls'), ('All files', '*.*')])
        if not pos_path:
            messagebox.showerror('viewer', 'A bin position table is required.')
            self.main_viewer.destroy()
            sys.exit(1)
        exp_path = filedialog.askopenfilename(
            parent=self.main_viewer,
            title='Select expression table (CID, gene_name, exp_value)',
            filetypes=[('CSV', '*.csv'), ('All files', '*.*')])
        if not exp_path:
            messagebox.showerror('viewer', 'An expression table is required.')
            self.main_viewer.destroy()
            sys.exit(1)

        pos_df = read_table(pos_path)
        pos_df = pos_df.rename(columns={'bin_x':'x','bin_y':'y'})
        self.table_dict['pos_df'] = table_unit(df = pos_df,
                                            df_name = 'pos_df')
        self.table_dict['exp_df'] = table_unit(df = read_table(exp_path),
                                            df_name = 'exp_df')


def read_table(path):
    if path.lower().endswith(('.xlsx', '.xls')):
        return pd.read_excel(path, index_col=0)
    return pd.read_csv(path, index_col=0)
                                                       
        