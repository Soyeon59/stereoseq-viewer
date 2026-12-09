from tksheet import Sheet
from copy import deepcopy
import tkinter as tk
import pandas as pd
import os
class Table_viewer():
    def __init__(self):
        self.table_dict = {}
        self.table_name = ""
        
    def view_table(self):
        self.window_table = tk.Tk()
        self.window_table_frame_1 = tk.Frame(self.window_table, width=400, height=600, bg="white")
        self.window_table_frame_2 = tk.Frame(self.window_table, width=600, height=600, bg="lightgray")
        self.window_table_frame_1.pack(side=tk.LEFT, fill=tk.BOTH, expand=False)
        self.window_table_frame_2.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        self.window_table.title("Main df")
        self.window_table.geometry("1000x600")
        
        self.table_read_btn = tk.Button(self.window_table_frame_1, text = '+', command = self.read_new_table)
        self.table_read_btn.pack(side=tk.TOP)
        
        self.sheet_popup_menu = tk.Menu(self.window_table_frame_1, tearoff=0)
        
        self.table_listbox = tk.Listbox(self.window_table_frame_1, selectmode = 'single', height=500, exportselection = False)
        self.table_listbox.bind("<Button-3>", self.show_popup_menu)
        self.update_table_list()
        self.sheet_popup_menu.add_command(label="set as pos_df", command=self.set_pos_df)
        self.sheet_popup_menu.add_command(label="set as exp_df", command=self.set_exp_df)
        self.table_listbox.bind("<<ListboxSelect>>", self.show_table)
        self.table_listbox.pack(side=tk.TOP)
        
        
        self.sheet = Sheet(
            self.window_table_frame_2,
            theme="light green",
            height=600,
            width=600
        )
        self.sheet.set_sheet_data([["No data available"]])
        self.sheet.grid()
        self.sheet.enable_bindings(("single_select",
                       "column_select",
                       "row_select",
                       "column_width_resize",
                       "arrowkeys",
                       "right_click_popup_menu",
                       "rc_select",
                       "rc_insert_row",
                       "rc_delete_row",
                       "copy",
                       "cut",
                       "paste",
                       "delete",
                       "undo",
                       "edit_cell",
                       "drag_select"))
    def set_pos_df(self):
        table_name = [self.table_listbox.get(i) for i in self.table_listbox.curselection()][0]
        self.table_dict['pos_df'] = deepcopy(self.table_dict[table_name])
        self.table_dict['pos_df'].df_name = 'pos_df'
    def set_exp_df(self):
        table_name = [self.table_listbox.get(i) for i in self.table_listbox.curselection()][0]
        self.table_dict['exp_df'] = deepcopy(self.table_dict[table_name])
        self.table_dict['exp_df'].df_name = 'exp_df'
    def update_table_list(self):
        self.table_listbox.delete(0,tk.END)
        if len(self.table_dict) > 0:
            for key in self.table_dict.keys():
                self.table_listbox.insert(tk.END, key)
                
    def show_table(self, event = False):
        self.table_name = self.table_listbox.get(self.table_listbox.curselection())
        self.sheet.set_sheet_data(
            data=self.table_dict[self.table_name].df.values.tolist())
        self.sheet.set_header_data(self.table_dict[self.table_name].df.columns)
    def read_new_table(self, event = False):
        table_new = tk.filedialog.askopenfilename()
        table_name = table_new.split('/')[-1].split('.')[0]
        if table_new.endswith('csv'):
            self.table_dict[table_name] = table_unit(df = pd.read_csv(table_new, index_col = 0),
                                                    df_name = table_name)
        self.update_table_list()
        
    def show_popup_menu(self, event):
        self.sheet_popup_menu.post(event.x_root, event.y_root)
class table_unit():
    def __init__(self, df, df_name, df_mother_name = None):
        self.df = df
        self.df_name = df_name
        self.df_mother_name = df_mother_name