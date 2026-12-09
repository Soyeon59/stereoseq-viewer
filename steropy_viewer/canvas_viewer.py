from io import text_encoding
import tkinter as tk
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.patches import Rectangle, Circle

class Canvas_viewer():
    def __init__(self):
        self.exp_dict = {}
        self.fullmap_exist = 0
        self.exp_viewer_exist = 0
        
        self.exp_dict["Background"] = exp_unit("Background")
        self.exp_dict["Background"].set_parameters({"view_target" : "ALL",
                                                    "s" : 50,
                                                    "cmap" : "Greys"})
        self.exp_unit_info = {}
        self.exp_comp_list = ['exp_name','view_target','alpha','bias_x','bias_y','s','cmap','vmin','vmax','view']
        
        for i in self.exp_comp_list:
            self.exp_unit_info[i] = ""
        self.text_dict = {}
        self.entry_dict = {}
        
    def canvas_setting(self, viewer, menubar):
        self.main_viewermenu = tk.Menu(self.main_menubar, tearoff = 0)
        self.main_viewermenu.add_command(label="Full map viewer", command=self.view_fullmap)
        self.main_viewermenu.add_command(label="Expression viewer", command=self.view_expression)
        
        menubar.add_cascade(label="Viewer", menu=self.main_viewermenu)
        self.dpi = 100
        self.main_fig = Figure(figsize=(10,10), dpi=self.dpi)
        self.main_ax = self.main_fig.add_subplot(111)
        self.canvas_main = FigureCanvasTkAgg(self.main_fig, master=viewer)
        self.canvas_main.get_tk_widget().pack()
        self.canvas_main.mpl_connect('scroll_event', self.zoom_in_out)
        
        r = 10
        self.main_canvas_x_min = self.table_dict['pos_df'].df.x.min() -r
        self.main_canvas_y_min = self.table_dict['pos_df'].df.y.min() -r
        self.main_canvas_x_max = self.table_dict['pos_df'].df.x.max() +r
        self.main_canvas_y_max = self.table_dict['pos_df'].df.y.max() +r
        
        self.main_canvas_x_min_now = self.table_dict['pos_df'].df.x.min() -r
        self.main_canvas_y_min_now = self.table_dict['pos_df'].df.y.min() -r
        self.main_canvas_x_max_now = self.table_dict['pos_df'].df.x.max() +r
        self.main_canvas_y_max_now = self.table_dict['pos_df'].df.x.max() +r
        
        for i in self.exp_dict.keys():
            self.cal_orders(i)
        
        self.update_view()
    def on_mainview_resized(self, event = False):
        self.update_view()
    def update_view(self, view_target = 'main'):
        if view_target == 'main':
            target_canvas = self.canvas_main
            target_fig = self.main_fig
            target_ax = self.main_ax
            target_x_min = self.main_canvas_x_min_now
            target_y_min = self.main_canvas_y_min_now
            target_x_max = self.main_canvas_x_max_now
            target_y_max = self.main_canvas_y_max_now
        elif view_target == 'fullmap':
            target_canvas = self.canvas_fullmap
            target_fig = self.fullmap_fig
            target_ax = self.fullmap_ax
            target_x_min = self.main_canvas_x_min
            target_y_min = self.main_canvas_y_min
            target_x_max = self.main_canvas_x_max
            target_y_max = self.main_canvas_y_max
            
        # over all
        target_ax.cla()    
        if len(self.exp_dict) > 0:
            for exp_case in self.exp_dict.values():
                if exp_case.view.lower() == 'true':
                    bias_x = ((float(exp_case.bias_x)>=0)-0.5)*2*np.sqrt(np.abs(float(exp_case.bias_x)))
                    bias_y = ((float(exp_case.bias_y)>=0)-0.5)*2*np.sqrt(np.abs(float(exp_case.bias_y)))*(target_y_max-target_y_min)/(target_fig.get_size_inches()[1]*self.dpi)/(target_x_max-target_x_min)*(target_fig.get_size_inches()[0]*self.dpi)
                    
                    if len(exp_case.exp_df) >0:
                        if view_target == 'fullmap':
                            exp_df_visualize = exp_case.exp_df
                        else:
                            exp_df_visualize = exp_case.exp_df.copy()
                            x_r = target_x_max-target_x_min
                            y_r = target_y_max-target_y_min
                            exp_df_visualize = exp_df_visualize[exp_df_visualize['x']>= target_x_min-x_r*0.05]
                            exp_df_visualize = exp_df_visualize[exp_df_visualize['x']<= target_x_max+x_r*0.05]
                            exp_df_visualize = exp_df_visualize[exp_df_visualize['y']>= target_y_min-y_r*0.05]
                            exp_df_visualize = exp_df_visualize[exp_df_visualize['y']<= target_y_max+y_r*0.05]
                        
                        if exp_case.vmin == exp_case.vmax:  
                            target_ax.scatter(exp_df_visualize['x'].values+ bias_x,
                                            exp_df_visualize['y'].values+ bias_y,
                                            c = exp_case.cmap,
                                            s = float(exp_case.s)/((target_x_max-target_x_min)/(target_fig.get_size_inches()[0]*self.dpi))**2,
                                            alpha = float(exp_case.alpha))
                        else:  
                            target_ax.scatter(exp_df_visualize['x'].values+ bias_x,
                                            exp_df_visualize['y'].values+ bias_y,
                                            c = exp_df_visualize['exp_value'].values,
                                            s = float(exp_case.s)/((target_x_max-target_x_min)/(target_fig.get_size_inches()[0]*self.dpi))**2,
                                            alpha = float(exp_case.alpha),
                                            cmap = exp_case.cmap,
                                            vmin = float(exp_case.vmin),
                                            vmax = float(exp_case.vmax))
        if view_target =='fullmap':
            rect_patch = Rectangle(
                (self.main_canvas_x_min_now, self.main_canvas_y_min_now), 
                self.main_canvas_x_max_now-self.main_canvas_x_min_now,
                self.main_canvas_y_max_now-self.main_canvas_y_min_now, 
                edgecolor='black', facecolor='none', linewidth=2
            )
            target_ax.add_patch(rect_patch)
        # self.ax.legend(handles=legend_items, loc='upper right', title='Signature gene')
        
        # target_ax.axis('off')
        target_ax.set_xlim(target_x_min, target_x_max)
        target_ax.set_ylim(target_y_min, target_y_max)
        target_canvas.draw()
        
    def view_fullmap(self):
        self.fullmap_onclick = 0
        self.fullmap_exist = 1
        
        self.fullmap_viewer = tk.Tk()
        self.fullmap_viewer.bind('<Destroy>', self.fullmap_quit)
        self.fullmap_viewer.title('fullmap')
        self.fullmap_viewer.geometry("300x300+650+50")
        
        self.fullmap_fig = Figure(figsize=(6,6), dpi=100)
        self.fullmap_ax = self.fullmap_fig.add_subplot(111)
        self.canvas_fullmap = FigureCanvasTkAgg(self.fullmap_fig, master=self.fullmap_viewer)
        self.canvas_fullmap.get_tk_widget().pack()
        self.update_view(view_target='fullmap')
        
        self.canvas_fullmap.mpl_connect('button_press_event', self.canvas_fullmap_on_click)
        self.canvas_fullmap.mpl_connect('button_release_event', self.canvas_fullmap_off_click)
        self.canvas_fullmap.mpl_connect('motion_notify_event', self.canvas_fullmap_on_drag)
        self.canvas_fullmap.mpl_connect('scroll_event', self.zoom_in_out)
        
    def fullmap_quit(self,event = False):
        self.fullmap_exist = 0
        
    def canvas_fullmap_off_click(self, event):
        self.fullmap_onclick = 0
        
    def canvas_fullmap_on_click(self, event):
        self.fullmap_onclick = 1
        self.canvas_fullmap_on_drag(event)
        
    def canvas_fullmap_on_drag(self, event):
        if self.fullmap_onclick == 1:
            x, y = int(event.xdata), int(event.ydata)
            d_x = (self.main_canvas_x_max_now - self.main_canvas_x_min_now)/2
            d_y = (self.main_canvas_y_max_now - self.main_canvas_y_min_now)/2
            self.main_canvas_x_max_now = int(x + d_x)
            self.main_canvas_y_max_now = int(y + d_y)
            self.main_canvas_x_min_now = int(x - d_x)
            self.main_canvas_y_min_now = int(y - d_y)
            self.update_view()
            self.update_view(view_target='fullmap')
               
    def zoom_in_out(self, event):
        x, y = int(event.xdata), int(event.ydata)
        if event.button == 'up': # zoom in
            self.main_canvas_x_max_now = int(x+(self.main_canvas_x_max_now-x)*8/10)
            self.main_canvas_x_min_now = int(x-(x-self.main_canvas_x_min_now)*8/10)
            if self.main_canvas_x_min_now >= self.main_canvas_x_max_now:
                self.main_canvas_x_max_now = self.main_canvas_x_min_now + 10
            self.main_canvas_y_max_now = int(y+(self.main_canvas_y_max_now-y)*8/10)
            self.main_canvas_y_min_now = int(y-(y-self.main_canvas_y_min_now)*8/10)
            if self.main_canvas_y_min_now >= self.main_canvas_y_max_now:
                self.main_canvas_y_max_now = self.main_canvas_y_min_now + 10
        elif event.button == 'down': # zoom out
            self.main_canvas_x_max_now = int(x+(self.main_canvas_x_max_now-x)*12/10)
            self.main_canvas_x_min_now = int(x-(x-self.main_canvas_x_min_now)*12/10)
            self.main_canvas_x_max_now = min(self.main_canvas_x_max_now,self.main_canvas_x_max)
            self.main_canvas_x_min_now = max(self.main_canvas_x_min_now,self.main_canvas_x_min)
            self.main_canvas_y_max_now = int(y+(self.main_canvas_y_max_now-y)*12/10)
            self.main_canvas_y_min_now = int(y-(y-self.main_canvas_y_min_now)*12/10)
            self.main_canvas_y_max_now = min(self.main_canvas_y_max_now,self.main_canvas_y_max)
            self.main_canvas_y_min_now = max(self.main_canvas_y_min_now,self.main_canvas_y_min)
        self.update_view()
        if self.fullmap_exist:
            self.update_view(view_target='fullmap')
    
    def view_expression(self):
        self.exp_viewer_exist = 1
        self.exp_viewer = tk.Tk()
        self.exp_selected_case = ""
        self.exp_viewer.bind('<Destroy>', self.exp_viewer_quit)
        self.exp_viewer.title('expression viewer')
        self.exp_viewer.geometry("800x600+650+350")
        
        self.exp_viewer_frame_1 = tk.Frame(self.exp_viewer, width=200, height=600, bg="white")
        self.exp_viewer_frame_2 = tk.Frame(self.exp_viewer, width=200, height=600, bg="white")
        self.exp_viewer_frame_3 = tk.Frame(self.exp_viewer, width=400, height=600, bg="green")
        self.exp_viewer_frame_1.pack(side=tk.LEFT)
        self.exp_viewer_frame_2.pack(side=tk.LEFT)
        self.exp_viewer_frame_3.pack(side=tk.LEFT, fill = 'both')
        
        self.exp_viewer_frame_1_1 = tk.Frame(self.exp_viewer_frame_1, width=200, height=300, bg="white")
        self.exp_viewer_frame_1_2 = tk.Frame(self.exp_viewer_frame_1, width=200, height=300, bg="green")
        self.exp_viewer_frame_1_1.pack(side=tk.TOP)
        self.exp_viewer_frame_1_2.pack(side=tk.TOP)
        
        
        self.exp_text_1 = tk.Label(self.exp_viewer_frame_1_1)
        self.exp_text_1.configure(text = 'exp_list')
        self.exp_text_1.pack()
        
        self.exp_list_1 = tk.Listbox(self.exp_viewer_frame_1_1,
                                            selectmode = 'single', 
                                            height=10, exportselection = False)
        self.exp_list_1.bind("<<ListboxSelect>>", self.select_exp)
        self.exp_list_1.bind("<Delete>", self.delete_exp_1)
        self.exp_list_1.bind("<Up>", self.exp_list_1_func_up)
        self.exp_list_1.bind("<Down>", self.exp_list_1_func_down)
        
        self.exp_text_2 = tk.Label(self.exp_viewer_frame_1_2)
        self.exp_text_2.configure(text = 'filter_list')
        self.exp_text_2.pack()
        
        self.exp_list_2 = tk.Listbox(self.exp_viewer_frame_1_2,
                                            selectmode = 'single', 
                                            height=10, exportselection = False)
        self.exp_list_2.bind("<<ListboxSelect>>", self.select_filter)
        self.exp_list_2.bind("<Delete>", self.delete_exp_2)
        
        self.exp_list_1.pack()
        self.exp_list_2.pack()
        self.update_exp_list_1()
        self.update_exp_list_2()
        
        self.exp_viewer_frame_1_1_btn = tk.Frame(self.exp_viewer_frame_1_1, width=200, height=100, bg="white")
        self.exp_viewer_frame_1_1_btn.pack(side=tk.TOP)
        
        self.exp_add_btn_1 = tk.Button(self.exp_viewer_frame_1_1_btn, 
                                       text = 'new', command = self.exp_add_1)
        self.exp_add_btn_1.pack(side = tk.LEFT)
        self.exp_add_btn_1_load = tk.Button(self.exp_viewer_frame_1_1_btn, 
                                       text = 'load', command = self.exp_load_1)
        self.exp_add_btn_1_load.pack(side = tk.LEFT)
        self.exp_add_btn_1_save = tk.Button(self.exp_viewer_frame_1_1_btn, 
                                       text = 'save', command = self.exp_save_1)
        self.exp_add_btn_1_save.pack(side = tk.LEFT)
        
        self.exp_viewer_frame_1_2_btn = tk.Frame(self.exp_viewer_frame_1_2, width=200, height=100, bg="white")
        self.exp_viewer_frame_1_2_btn.pack(side=tk.TOP)
        
        self.exp_add_btn_2 = tk.Button(self.exp_viewer_frame_1_2_btn, 
                                       text = 'new', command = self.exp_add_2)
        self.exp_add_btn_2.pack(side = tk.LEFT)
        self.exp_add_btn_2_load = tk.Button(self.exp_viewer_frame_1_2_btn, 
                                       text = 'load', command = self.exp_load_2)
        self.exp_add_btn_2_load.pack(side = tk.LEFT)
        self.exp_add_btn_2_save = tk.Button(self.exp_viewer_frame_1_2_btn, 
                                       text = 'save', command = self.exp_save_2)
        self.exp_add_btn_2_save.pack(side = tk.LEFT)
        
        for i in self.exp_comp_list:
            self.text_dict[i] = tk.Entry(self.exp_viewer_frame_2, 
                                        width = 15, background = 'gray')
            self.text_dict[i].insert(0, i)
            self.entry_dict[i] = tk.Entry(self.exp_viewer_frame_2, 
                                        width = 15)
            self.entry_dict[i].bind("<Return>", self.update_unit)
            self.text_dict[i].pack()
            self.entry_dict[i].pack()
        
        # frame 3
        self.exp_viewer_frame_3_1 = tk.Frame(self.exp_viewer_frame_3, width=400, height=200, bg="white")
        self.exp_viewer_frame_3_2 = tk.Frame(self.exp_viewer_frame_3, width=400, height=400, bg="green")
        self.exp_viewer_frame_3_1.pack(side=tk.TOP)
        self.exp_viewer_frame_3_2.pack(side=tk.TOP)
        
        
        self.exphist_fig = Figure(figsize=(4,2), dpi=100)
        self.exphist_ax = self.exphist_fig.add_subplot(111)
        self.canvas_exphist = FigureCanvasTkAgg(self.exphist_fig, master=self.exp_viewer_frame_3_1)
        self.canvas_exphist.get_tk_widget().pack()
        
        
        self.dotshape_fig = Figure(figsize=(4,4), dpi=self.dpi)
        self.dotshape_ax = self.dotshape_fig.add_subplot(111)
        self.canvas_dotshape = FigureCanvasTkAgg(self.dotshape_fig, master=self.exp_viewer_frame_3_2)
        self.canvas_dotshape.get_tk_widget().pack()
        self.update_dotshape_view()
    
    
    
    def delete_exp_1(self, event = False):
        exp_case = self.exp_list_1.get(self.exp_list_1.curselection())
        del(self.exp_dict[exp_case])
        
        self.update_view()
        if self.fullmap_exist:
            self.update_view(view_target='fullmap')
        self.update_exp_list_1()
        self.update_exp_list_2()
        self.exp_selected_case = self.exp_list_1.get(0)
        self.update_dotshape_view()
        self.update_exphist_view()
    
    def delete_exp_2(self, event = False):
        exp_case = self.exp_list_1.get(self.exp_list_1.curselection())
        filter_case = self.exp_list_2.get(self.exp_list_2.curselection())
        self.exp_dict[exp_case].filter_order.remove(filter_case)
        self.update_exp_list_1()
        self.update_exp_list_2()
        self.cal_orders(exp_case)
        self.update_view()
        if self.fullmap_exist:
            self.update_view(view_target='fullmap')
        self.update_dotshape_view()
        self.update_exphist_view()
        
    def exp_list_1_func_up(self, event = False):
        exp_case_idx = self.exp_list_1.curselection()[0]
        if exp_case_idx == 0:
            return
        else:
            l = list(range(len(self.exp_dict.keys())))
            l[exp_case_idx], l[exp_case_idx-1] = l[exp_case_idx-1], l[exp_case_idx]
            idx = [self.exp_list_1.get(i) for i in l]
            self.exp_dict = dict(sorted(self.exp_dict.items(), key=lambda k: idx.index(k[0])))
            self.update_exp_list_1()
            self.update_view()
            if self.fullmap_exist:
                self.update_view(view_target='fullmap')
            self.update_dotshape_view()
            self.exp_list_1.activate(exp_case_idx-1)
        
    def exp_list_1_func_down(self, event = False):
        exp_case_idx = self.exp_list_1.curselection()[0]
        if exp_case_idx == len(self.exp_dict)-1:
            return
        else:
            l = list(range(len(self.exp_dict.keys())))
            l[exp_case_idx], l[exp_case_idx+1] = l[exp_case_idx+1], l[exp_case_idx]
            idx = [self.exp_list_1.get(i) for i in l]
            self.exp_dict = dict(sorted(self.exp_dict.items(), key=lambda k: idx.index(k[0])))
            self.update_exp_list_1()
            self.update_view()
            
            if self.fullmap_exist:
                self.update_view(view_target='fullmap')
            self.update_dotshape_view()
            self.exp_list_1.activate(exp_case_idx+1)
            
    def exp_load_1(self):
        table_name = tk.filedialog.askopenfilename()
        table_df = pd.read_csv(table_name, dtype = str, sep = ',')
        print(table_df)
        for n in range(len(table_df)):
            exp_name = table_df.loc[n,'exp_name']
            if exp_name not in self.exp_dict.keys():
                self.exp_dict[exp_name] = exp_unit(exp_name)

            for i in self.exp_comp_list:
                setattr(self.exp_dict[exp_name],i,table_df.loc[n,i])
            self.cal_orders(exp_name)
        self.update_exp_list_1()
        self.update_view()
        if self.fullmap_exist:
            self.update_view(view_target='fullmap')
        self.update_dotshape_view()
    def exp_save_1(self):
        table_name = tk.filedialog.asksaveasfilename()
        if not table_name.endswith('.csv'):
            table_name = table_name+'.csv'
        table_df = pd.DataFrame(columns = self.exp_comp_list)
        for exp_name in self.exp_dict.keys():
            table_df.loc[len(table_df)] = [getattr(self.exp_dict[exp_name],i) for i in self.exp_comp_list]
        table_df.to_csv(table_name, index = False)
    def exp_load_2(self):
        table_name = tk.filedialog.askopenfilename()
        table_df = pd.read_csv(table_name, dtype = str, sep = ',').set_index('exp_name')
        print(table_df)
        for exp_name in table_df.index.unique():
            if exp_name in self.exp_dict.keys():
                self.exp_dict[exp_name].filter_order = table_df.loc[[exp_name],['filter_order']].values[:,0].tolist()
            self.cal_orders(exp_name)
        self.update_exp_list_2()
        self.update_view()
        if self.fullmap_exist:
            self.update_view(view_target='fullmap')
    def exp_save_2(self):
        table_name = tk.filedialog.asksaveasfilename()
        if not table_name.endswith('.csv'):
            table_name = table_name+'.csv'
        table_df = pd.DataFrame(columns = ['exp_name','filter_order'])
        for exp_name in self.exp_dict.keys():
            if len(self.exp_dict[exp_name].filter_order) > 0:
                for filter_order in self.exp_dict[exp_name].filter_order:
                    table_df.loc[len(table_df)] = [exp_name, filter_order]
        table_df.to_csv(table_name, index = False)
    
    def update_exphist_view(self):
        if self.exp_selected_case is not None:
            exp_case = self.exp_dict[self.exp_selected_case]
            self.exphist_ax.cla()    
            n, bins = np.histogram(exp_case.exp_df['exp_value'].values,
                                   bins=np.linspace(exp_case.exp_df['exp_value'].values.min(),exp_case.exp_df['exp_value'].values.max(),51))
            bar_w = bins[1] - bins[0]
            bar_loc = (bins[1:] + bins[:-1])/2
            if exp_case.vmin == exp_case.vmax:
                color_list = exp_case.cmap
            else:
                bar_cmap = getattr(plt.cm, exp_case.cmap)
                bar_sub_count = np.sum((bar_loc>=float(exp_case.vmin))*(bar_loc<=float(exp_case.vmax)))
                color_list = [bar_cmap(0) for _ in range(np.sum(bar_loc<float(exp_case.vmin)))]
                color_list += [bar_cmap(i) for i in np.linspace(0, 1, bar_sub_count+1)[:bar_sub_count]]
                color_list += [bar_cmap(np.linspace(0, 1, bar_sub_count+1)[bar_sub_count-1]) for _ in range(np.sum(bar_loc>float(exp_case.vmax)))]
            self.exphist_ax.bar(bar_loc, n,
                    color =  color_list,
                    width=bar_w, align='center')
            
            self.exphist_ax.plot([float(exp_case.vmin),float(exp_case.vmin)], [0,np.max(n)], 'k')
            self.exphist_ax.plot([float(exp_case.vmax),float(exp_case.vmax)], [0,np.max(n)], 'k')
            
            self.canvas_exphist.draw()
    def update_dotshape_view(self):
        self.dotshape_ax.cla()
        r = 1e-5
        for exp_case in self.exp_dict.values():
            if exp_case.view.lower() == 'true':
                bias_x = ((float(exp_case.bias_x)>=0)-0.5)*2*np.sqrt(np.abs(float(exp_case.bias_x))/np.pi)
                bias_y = ((float(exp_case.bias_y)>=0)-0.5)*2*np.sqrt(np.abs(float(exp_case.bias_y))/np.pi)
                r = np.max([r,np.sqrt(float(exp_case.s)/np.pi)+np.abs(bias_x),np.sqrt(float(exp_case.s)/np.pi)+np.abs(bias_y)])
        self.dotshape_ax.set_xlim(-r*11/10, r*11/10)
        self.dotshape_ax.set_ylim(-r*11/10, r*11/10)
            
        for exp_case in self.exp_dict.values():
            
            bias_x = ((float(exp_case.bias_x)>=0)-0.5)*2*np.sqrt(np.abs(float(exp_case.bias_x))/np.pi)
            bias_y = ((float(exp_case.bias_y)>=0)-0.5)*2*np.sqrt(np.abs(float(exp_case.bias_y))/np.pi)
            if exp_case.vmin==exp_case.vmax:
                Circle_patch = Circle((bias_x,bias_y),
                                    radius = np.sqrt(float(exp_case.s)/np.pi),
                                    color = exp_case.cmap,
                                    alpha = float(exp_case.alpha)
                                    )
            else:
                Circle_patch = Circle((bias_x,bias_y),
                                    radius = np.sqrt(float(exp_case.s)/np.pi),
                                    color = getattr(plt.cm, exp_case.cmap)(1-0.01),
                                    alpha = float(exp_case.alpha)
                                    )
            self.dotshape_ax.add_patch(Circle_patch)
        
        self.canvas_dotshape.draw()
        
    def exp_viewer_quit(self,event = False):
        self.exp_viewer_exist = 0     
        
    def select_exp(self, event = False):
        self.exp_selected_case = self.exp_list_1.get(self.exp_list_1.curselection())
        self.update_exp_list_2()
        self.update_frame_2()
        self.update_exphist_view()
        
        
        
    def update_frame_2(self):
        subunit = self.exp_dict[self.exp_selected_case]
        for i in self.exp_comp_list:
            self.exp_unit_info[i] = getattr(subunit,i)
            self.entry_dict[i].delete(0,tk.END)
            self.entry_dict[i].insert(0,self.exp_unit_info[i])

    def update_unit(self, event = False):
        target_changed = 0
        for i in self.exp_comp_list:
            
            self.exp_unit_info[i] = self.entry_dict[i].get()
            if i == 'view_target':
                if getattr(self.exp_dict[self.exp_selected_case], i) != self.exp_unit_info[i]:
                    target_changed = 1
            if i == 'exp_name':
                if getattr(self.exp_dict[self.exp_selected_case], i) != self.exp_unit_info[i]:
                    setattr(self.exp_dict[self.exp_selected_case],i,self.exp_unit_info[i])
                    self.exp_dict[self.exp_unit_info[i]] = self.exp_dict.pop(self.exp_selected_case)
                    self.exp_selected_case = self.exp_unit_info[i]
                    self.update_exp_list_1()
            else:
                setattr(self.exp_dict[self.exp_selected_case],i,self.exp_unit_info[i])

        self.cal_orders()
        if target_changed:
            self.new_v_range()
        self.update_exphist_view()
        self.update_dotshape_view()
        self.update_view()
        
        if self.fullmap_exist:
            self.update_view(view_target='fullmap')
    
    def select_filter(self, event = False):
        pass
        
    def exp_add_1(self):
        n = 0
        while True:
            new_name = f"Unnamed:{n}"
            if new_name not in self.exp_dict.keys():
                break
            n+=1
        self.exp_dict[new_name] = exp_unit(new_name)
        self.update_exp_list_1()
        self.exp_selected_case = new_name
        self.cal_orders()
        self.new_v_range()
        self.update_exphist_view()
        self.update_view()
        self.update_dotshape_view()
        
    def exp_add_2(self):
        if len(self.exp_list_1.curselection()) == 1:
            self.sub_win = tk.Tk()
            self.sub_win_input = tk.Entry(self.sub_win)
            self.sub_win_input.bind("<Return>", self.quit_sub_win)
            self.sub_win_input.pack()
            
    def quit_sub_win(self, event = False):
        new_order = self.sub_win_input.get()
        print(new_order)
        # check if it is possible order
        if self.chk_order(new_order):
            self.exp_dict[self.exp_selected_case].filter_order += [new_order]
            
            self.update_exp_list_2()
            

            self.sub_win.destroy()
            self.cal_orders()
            self.update_exphist_view()
            self.update_view()
            if self.fullmap_exist:
                self.update_view(view_target='fullmap')
        
        
    def chk_order(self, new_order):
        if new_order == '+':
            return True
        new_order_gene, new_order_cal, new_order_val = new_order.split(" ")
        df = self.table_dict['exp_df'].df
        if new_order_gene not in df['gene_name'].values:
            print(f'wrong gene name {new_order_gene}')
            return False
        if new_order_cal not in ['>','==','<','>=','<=', '!=']:
            print(f'wrong cal symbol {new_order_cal}')
            return False
        if not new_order_val.isnumeric():
            print(f'wrong value {new_order_val}')
            return False
        
        return True     
        
    def update_exp_list_1(self):
        self.exp_list_1.delete(0,tk.END)
        if len(self.exp_dict) > 0:
            for key in self.exp_dict.keys():
                self.exp_list_1.insert(tk.END, key)
            
    def update_exp_list_2(self):
        if self.exp_selected_case != "":
            self.exp_list_2.delete(0,tk.END)
            if len(self.exp_dict[self.exp_selected_case].filter_order) > 0:
                for order in self.exp_dict[self.exp_selected_case].filter_order:
                    self.exp_list_2.insert(tk.END, order)
                
    def cal_orders(self, exp_case = None):
        if exp_case is None:
            exp_case = self.exp_selected_case
        order_list = self.exp_dict[exp_case].filter_order
        filtered_CID_ori = set(self.table_dict['pos_df'].df['CID'].values)
        filtered_CID = filtered_CID_ori.copy()
        filtered_CID_list = []
        for order in order_list:
            if order == "+":
                filtered_CID_list += [filtered_CID]
                filtered_CID = filtered_CID_ori.copy()
                continue
            order_gene, order_cal, order_val = order.split(" ")
            exp_df_sub = self.table_dict['exp_df'].df.set_index('gene_name').loc[order_gene]
            if order_cal == ">":
                CID_sub = exp_df_sub[exp_df_sub['exp_value'] > float(order_val)]['CID'].values
            elif order_cal =="<":
                CID_sub = exp_df_sub[exp_df_sub['exp_value'] < float(order_val)]['CID'].values
            elif order_cal == ">=":
                CID_sub = exp_df_sub[exp_df_sub['exp_value'] >= float(order_val)]['CID'].values
            elif order_cal =="<=":
                CID_sub = exp_df_sub[exp_df_sub['exp_value'] <= float(order_val)]['CID'].values
            elif order_cal == "!=":
                CID_sub = exp_df_sub[exp_df_sub['exp_value'] != float(order_val)]['CID'].values
            elif order_cal == "==":
                if float(order_val) == 0:
                    CID_sub = filtered_CID - set(exp_df_sub['CID'].values)
                else:
                    CID_sub = exp_df_sub[exp_df_sub['exp_value'] != float(order_val)]
            filtered_CID = filtered_CID.intersection(CID_sub)
        filtered_CID_list += [filtered_CID]
        filtered_CID_all = set().union(*filtered_CID_list)
        if self.exp_dict[exp_case].view_target is None:
            pass
        elif self.exp_dict[exp_case].view_target == "ALL":
            A = self.table_dict['exp_df'].df.set_index('CID').loc[list(filtered_CID_all)].reset_index()
            A = A.set_index('gene_name').groupby('CID').count()
            A.iloc[:] = 1
            self.exp_dict[exp_case].exp_df = pd.concat([self.table_dict['pos_df'].df.set_index('CID').loc[A.index], A], axis = 1)
            
        else:
            A = self.table_dict['exp_df'].df.set_index('CID').loc[list(filtered_CID_all)].reset_index()
            
            A = A.set_index('gene_name').loc[self.exp_dict[exp_case].view_target].set_index('CID')
            self.exp_dict[exp_case].exp_df = pd.concat([self.table_dict['pos_df'].df.set_index('CID').loc[A.index], A], axis = 1)
    def new_v_range(self):
        exp_case = self.exp_selected_case
        self.exp_dict[exp_case].vmin = self.exp_dict[exp_case].exp_df['exp_value'].min()
        self.exp_dict[exp_case].vmax = self.exp_dict[exp_case].exp_df['exp_value'].max()
        r = (self.exp_dict[exp_case].vmax - self.exp_dict[exp_case].vmin)/10
        self.exp_dict[exp_case].vmin -= r
        self.exp_dict[exp_case].vmax += r
        self.exp_dict[exp_case].vmin = str(self.exp_dict[exp_case].vmin)
        self.exp_dict[exp_case].vmax = str(self.exp_dict[exp_case].vmax)
class exp_unit():
    def __init__(self, exp_name):
        self.exp_comp_list = ['exp_name','view_target','alpha','bias_x','bias_y','s','cmap','vmin','vmax','view']
        self.exp_name = exp_name
        self.exp_df = pd.DataFrame()
        self.filter_order = []
        self.view_target = "Cxcl12" # sample
        self.alpha = '1'
        self.bias_x = '0'
        self.bias_y = '0'
        self.s = '10'
        self.cmap = 'Reds'
        self.vmin = '0'
        self.vmax = '1'
        self.view = 'True'
    def set_parameters(self, args):
        for i in self.exp_comp_list:
            setattr(self,i,args.get(i,getattr(self,i)))