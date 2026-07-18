import pandas as pd
import time
import os
import threading
import subprocess
from tkinter import Tk, Toplevel, Label, Button, Entry, Radiobutton, StringVar, Listbox, Scrollbar, ttk, messagebox, SINGLE, END, NORMAL, DISABLED, Canvas
from tkinter import filedialog
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

class ExamCheckerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("ကျောင်းသားအောင်စာရင်း အလိုအလျောက်စစ်စနစ် (PRO)")
        self.root.geometry("680x850") 
        self.root.resizable(True, True)
        
        self.primary_color = "#1E3A8A" 
        self.accent_color = "#10B981"  
        self.danger_color = "#EF4444" 
        
        self.file_path = ""
        self.sheet_name = ""
        self.is_running = False 
        self.output_file_to_open = "" 
        
        # --- Responsive Scrollable Window Setup ---
        self.canvas = Canvas(self.root, borderwidth=0, highlightthickness=0)
        self.scrollbar = Scrollbar(self.root, orient="vertical", command=self.canvas.yview)
        self.main_frame = ttk.Frame(self.canvas)
        
        self.main_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        self.canvas_frame_id = self.canvas.create_window((0, 0), window=self.main_frame, anchor="nw")
        self.canvas.bind('<Configure>', self._on_canvas_configure)
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.root.bind_all("<MouseWheel>", self._on_mousewheel)
        
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")
        
        self.create_widgets()

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")

    def _on_canvas_configure(self, event):
        self.canvas.itemconfigure(self.canvas_frame_id, width=event.width)

    def create_widgets(self):
        title_lbl = Label(self.main_frame, text="အောင်စာရင်း အလိုအလျောက်စစ်ဆေးမည့် App", font=("Pyidaungsu", 16, "bold"), fg=self.primary_color, pady=10)
        title_lbl.pack(fill="x")

        # ----------------------------------------------------
        # FRAME: ဝက်ဘ်ဆိုက် URL သတ်မှတ်ခြင်း
        # ----------------------------------------------------
        url_frame = ttk.LabelFrame(self.main_frame, text=" စစ်ဆေးမည့် ဝက်ဘ်ဆိုက်လိပ်စာ (URL) ", padding=10)
        url_frame.pack(fill="x", padx=15, pady=5)
        
        self.ent_url = Entry(url_frame, font=("Consolas", 11), fg=self.primary_color)
        self.ent_url.insert(0, "https://result.dme.gov.mm/matric")
        self.ent_url.pack(fill="x", padx=5, pady=2)

        # ----------------------------------------------------
        # FRAME 1: Option ရွေးချယ်ခြင်း
        # ----------------------------------------------------
        opt_frame = ttk.LabelFrame(self.main_frame, text=" အသုံးပြုလိုသည့် စနစ်ကို ရွေးချယ်ပါ ", padding=10)
        opt_frame.pack(fill="x", padx=15, pady=5)
        
        self.opt_var = StringVar(value="1")
        
        Radiobutton(opt_frame, text="Option [1] - Excel ဇယားဖိုင်ဖြင့် စစ်ဆေးခြင်း", variable=self.opt_var, value="1", font=("Pyidaungsu", 10), command=self.toggle_inputs).grid(row=0, column=0, sticky="w", pady=2)
        Radiobutton(opt_frame, text="Option [2] - အက္ခရာတစ်ခုတည်းဖြင့် စာစစ်ဌာနတစ်ခုလုံးစစ်ခြင်း (၁ မှ စ၍)", variable=self.opt_var, value="2", font=("Pyidaungsu", 10), command=self.toggle_inputs).grid(row=1, column=0, sticky="w", pady=2)
        Radiobutton(opt_frame, text="Option [3] - အက္ခရာတစ်ခုတည်းကို ကိန်းဂဏန်းအပိုင်းအခြားအလိုက်စစ်ခြင်း", variable=self.opt_var, value="3", font=("Pyidaungsu", 10), command=self.toggle_inputs).grid(row=2, column=0, sticky="w", pady=2)
        Radiobutton(opt_frame, text="Option [4] - အက္ခရာပေါင်းစုံကို ကိန်းဂဏန်းအပိုင်းအခြားအလိုက်စစ်ခြင်း", variable=self.opt_var, value="4", font=("Pyidaungsu", 10), command=self.toggle_inputs).grid(row=3, column=0, sticky="w", pady=2)

        # ----------------------------------------------------
        # FRAME: ရလဒ် သိမ်းဆည်းလိုသည့် ပုံစံရွေးချယ်ခြင်း (Filter)
        # ----------------------------------------------------
        filter_frame = ttk.LabelFrame(self.main_frame, text=" ဇယားဖိုင်ထဲသို့ မည်သည့်ရလဒ်များကို သိမ်းဆည်းမည်နည်း။ ", padding=10)
        filter_frame.pack(fill="x", padx=15, pady=5)
        
        self.filter_var = StringVar(value="all")
        
        Radiobutton(filter_frame, text="အောင်မြင်သူ + ကျရှုံးသူ အားလုံးကို သိမ်းမည် (Sheet ၂ ခုခွဲ၍)", variable=self.filter_var, value="all", font=("Pyidaungsu", 10)).grid(row=0, column=0, sticky="w", pady=2)
        Radiobutton(filter_frame, text="အောင်မြင်သူ စာရင်း သက်သက်သာ သိမ်းမည်", variable=self.filter_var, value="pass", font=("Pyidaungsu", 10)).grid(row=0, column=1, sticky="w", pady=2)
        Radiobutton(filter_frame, text="ကျရှုံးသူ စာရင်း သက်သက်သာ သိမ်းမည်", variable=self.filter_var, value="fail", font=("Pyidaungsu", 10)).grid(row=1, column=0, sticky="w", pady=2)

        # ----------------------------------------------------
        # FRAME 2: အချက်အလက်များ ဖြည့်စွက်ခြင်း (Dynamic Inputs)
        # ----------------------------------------------------
        self.input_frame = ttk.LabelFrame(self.main_frame, text=" လိုအပ်သော အချက်အလက်များ ဖြည့်သွင်းပါ ", padding=10)
        self.input_frame.pack(fill="x", padx=15, pady=5)
        self.input_frame.columnconfigure(1, weight=1)
        
        self.btn_browse = Button(self.input_frame, text="📁 Excel ဖိုင်ရွေးရန်", command=self.browse_excel, bg=self.primary_color, fg="white", font=("Pyidaungsu", 10))
        self.btn_browse.grid(row=0, column=0, padx=5, pady=5, sticky="w")
        
        self.lbl_file = Label(self.input_frame, text="ဖိုင်ရွေးချယ်ထားခြင်းမရှိသေးပါ", font=("Pyidaungsu", 9), fg="gray", wraplength=400, justify="left")
        self.lbl_file.grid(row=0, column=1, padx=5, pady=5, sticky="ew")
        
        Label(self.input_frame, text="ရွေးချယ်ထားသည့် Sheet:", font=("Pyidaungsu", 10)).grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.lbl_sheet = Label(self.input_frame, text="-", font=("Pyidaungsu", 10, "bold"), fg=self.accent_color)
        self.lbl_sheet.grid(row=1, column=1, padx=5, pady=5, sticky="w")

        ttk.Separator(self.input_frame, orient="horizontal").grid(row=2, column=0, columnspan=3, sticky="ew", pady=10)

        Label(self.input_frame, text="ခုံနံပါတ် အက္ခရာ (ကော်မာ ခြားနိုင်သည်):", font=("Pyidaungsu", 10)).grid(row=3, column=0, padx=5, pady=5, sticky="w")
        self.ent_prefix = Entry(self.input_frame, font=("Pyidaungsu", 10))
        self.ent_prefix.grid(row=3, column=1, padx=5, pady=5, sticky="ew")
        Label(self.input_frame, text="ဥပမာ - စဟမ သို့မဟုတ် စဟမ, ကခဂ", font=("Pyidaungsu", 9), fg="gray").grid(row=3, column=2, padx=5, pady=5, sticky="w")

        Label(self.input_frame, text="စတင်မည့် ဂဏန်း (Start):", font=("Pyidaungsu", 10)).grid(row=4, column=0, padx=5, pady=5, sticky="w")
        self.ent_start = Entry(self.input_frame, font=("Pyidaungsu", 10), width=15)
        self.ent_start.grid(row=4, column=1, padx=5, pady=5, sticky="w")

        Label(self.input_frame, text="ဆုံးမည့် ဂဏန်း (End):", font=("Pyidaungsu", 10)).grid(row=5, column=0, padx=5, pady=5, sticky="w")
        self.ent_end = Entry(self.input_frame, font=("Pyidaungsu", 10), width=15)
        self.ent_end.grid(row=5, column=1, padx=5, pady=5, sticky="w")

        # ----------------------------------------------------
        # FRAME 3: Status နှင့် ရလဒ်ပြသရန် နေရာ
        # ----------------------------------------------------
        status_frame = ttk.LabelFrame(self.main_frame, text=" လုပ်ဆောင်ချက် အခြေအနေပြကွက် (ဖိုင်စာရင်းကို နှစ်ချက်နှိပ်၍ ဖွင့်နိုင်သည်) ", padding=10)
        status_frame.pack(fill="x", padx=15, pady=5)
        
        self.lbl_status = Label(status_frame, text="အဆင်သင့်...", font=("Pyidaungsu", 10, "bold"), fg=self.primary_color)
        self.lbl_status.pack(anchor="w")
        
        log_frame = ttk.Frame(status_frame)
        log_frame.pack(fill="x", pady=5)
        
        log_scroll = Scrollbar(log_frame)
        log_scroll.pack(side="right", fill="y")
        
        self.log_box = Listbox(log_frame, yscrollcommand=log_scroll.set, font=("Consolas", 10), bg="#F3F4F6", height=9, selectmode=SINGLE)
        self.log_box.pack(side="left", fill="x", expand=True)
        log_scroll.config(command=self.log_box.yview)
        
        self.log_box.bind("<Double-1>", self.open_excel_file_event)

        # ခလုတ်များ စုစည်းမှု Frame
        btn_frame = ttk.Frame(self.main_frame)
        btn_frame.pack(pady=15)

        self.btn_start = Button(btn_frame, text="🚀 စတင်စစ်ဆေးမည်", command=self.start_process_thread, bg=self.accent_color, fg="white", font=("Pyidaungsu", 12, "bold"), padx=20, pady=6)
        self.btn_start.grid(row=0, column=0, padx=10)
        
        self.btn_stop = Button(btn_frame, text="🛑 Stop (ရပ်မည်)", command=self.stop_process, bg=self.danger_color, fg="white", font=("Pyidaungsu", 12, "bold"), padx=20, pady=6, state=DISABLED)
        self.btn_stop.grid(row=0, column=1, padx=10)
        
        self.toggle_inputs()

    def toggle_inputs(self):
        opt = self.opt_var.get()
        if opt == "1":
            self.btn_browse.config(state=NORMAL)
            self.ent_prefix.config(state=DISABLED)
            self.ent_start.config(state=DISABLED)
            self.ent_end.config(state=DISABLED)
        elif opt == "2":
            self.btn_browse.config(state=DISABLED)
            self.ent_prefix.config(state=NORMAL)
            self.ent_start.config(state=DISABLED)
            self.ent_end.config(state=DISABLED)
        elif opt in ["3", "4"]:
            self.btn_browse.config(state=DISABLED)
            self.ent_prefix.config(state=NORMAL)
            self.ent_start.config(state=NORMAL)
            self.ent_end.config(state=NORMAL)

    def browse_excel(self):
        file_path = filedialog.askopenfilename(title="Excel ဖိုင်ကို ရွေးချယ်ပါ", filetypes=[("Excel Files", "*.xlsx *.xls")])
        if not file_path: return
        
        self.file_path = file_path
        self.lbl_file.config(text=os.path.basename(file_path), fg="black")
        
        xl = pd.ExcelFile(file_path)
        sheet_names = xl.sheet_names
        
        popup = Toplevel(self.root)
        popup.title("Sheet ရွေးချယ်ရန်")
        popup.geometry("340x300")
        popup.resizable(False, False)
        popup.attributes('-topmost', True)
        popup.grab_set()
        
        Label(popup, text="အသုံးပြုလိုသည့် Sheet ကို ရွေးပါ-\n(နာမည်ကို နှစ်ချက်ဆင့်နှိပ်၍လည်း ရွေးနိုင်သည်)", font=("Pyidaungsu", 10), justify="center", pady=5).pack()
        
        list_frame = ttk.Frame(popup)
        list_frame.pack(fill="both", expand=True, padx=15, pady=5)
        
        scrollbar = Scrollbar(list_frame)
        scrollbar.pack(side="right", fill="y")
        
        listbox = Listbox(list_frame, selectmode=SINGLE, font=("Pyidaungsu", 10), yscrollcommand=scrollbar.set)
        for sheet in sheet_names: listbox.insert(END, sheet)
        listbox.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=listbox.yview)
        listbox.select_set(0)
        
        def confirm_sheet(event=None):
            selection = listbox.curselection()
            if selection:
                self.sheet_name = listbox.get(selection[0])
                self.lbl_sheet.config(text=self.sheet_name)
                popup.destroy()
        
        listbox.bind("<Double-1>", confirm_sheet)
        Button(popup, text="အိုကေ (ရွေးချယ်မည်)", command=confirm_sheet, bg=self.accent_color, fg="white", font=("Pyidaungsu", 10, "bold"), padx=15, pady=3).pack(pady=10)

    def convert_to_myanmar_num(self, number):
        return str(number).translate(str.maketrans("0123456789", "၀၁၂၃၄၅၆၇၈၉"))

    def check_single_roll(self, driver, target_url, prefix, number_mm):
        try:
            if driver.current_url != target_url:
                driver.get(target_url)
            
            wait = WebDriverWait(driver, 12)
            input_box1 = wait.until(EC.presence_of_element_located((By.XPATH, "//input[@placeholder='ဥပမာ - ကခဂ']")))
            input_box2 = driver.find_element(By.XPATH, "//input[@placeholder='ဥပမာ - ၁၂၃']")
            search_button = driver.find_element(By.XPATH, "//button[contains(text(), 'စစ်ဆေးမည်')]")
            
            input_box1.clear()
            input_box1.send_keys(prefix)
            input_box2.clear()
            input_box2.send_keys(number_mm)
            search_button.click()
            
            time.sleep(1.2)
            page_text = driver.page_source
            
            if "အောင်မြင်ပါသည်။" in page_text:
                student_name = "မသိပါ"
                distinction = "မရှိပါ"
                try:
                    full_body = driver.find_element(By.TAG_NAME, "body").text
                    if "အမည်:" in full_body:
                        student_name = full_body.split("အမည်:")[1].split("\n")[0].strip()
                    elif "အမည် -" in full_body:
                        student_name = full_body.split("အမည် -")[1].split("\n")[0].strip()
                        
                    if "ဂုဏ်ထူး:" in full_body:
                        parts = full_body.split("ဂုဏ်ထူး:")
                        raw_dist = parts[1].split("\n")[0].strip()
                        if "မရှိပါ။" not in raw_dist and raw_dist: distinction = raw_dist
                except: pass
                
                # အောင်စာရင်းထဲဝင်သော်လည်း အမည်မသိရပါက ကျရှုံးအဖြစ် သတ်မှတ်ခြင်းကို ပြင်ဆင်ခြင်း
                if student_name == "မသိပါ":
                    return "ကျရှုံး", "အမည်မသိပါ", "-"
                    
                return "အောင်မြင်", student_name, distinction
            elif "အောင်စာရင်းတွင်ရှာမတွေ့ပါ။" in page_text:
                return "ကျရှုံး", "အမည်မသိပါ", "-"
            else:
                return "စစ်မရပါ", "အမည်မသိပါ", "-"
        except Exception as e:
            return "Error (စာမျက်နှာမပွင့်သေးပါ)", "-", "-"

    def save_filtered_excel(self, results_list, raw_filename):
        if not results_list:
            self.log("⚠️ မည်သည့်ကျောင်းသားစာရင်းမျှ မရှိသဖြင့် ဖိုင်မထုတ်ပေးပါ။")
            return
            
        import os
        import pandas as pd
        from openpyxl.styles import Font, Alignment, Border, Side
        
        output_folder = "output"
        if not os.path.exists(output_folder):
            os.makedirs(output_folder)
            
        base_name = os.path.basename(raw_filename)
        default_filename = os.path.join(output_folder, base_name)
        
        df = pd.DataFrame(results_list)
        
        # --- ဂုဏ်ထူးအရေအတွက် တွက်ချက်ခြင်း ---
        def count_distinctions(val):
            if pd.isna(val) or val == 'မရှိပါ' or val == '-':
                return None 
            subjects = [s.strip() for s in str(val).split('၊') if s.strip()]
            return len(subjects) if len(subjects) > 0 else None
            
        df['စုစုပေါင်း ဂုဏ်ထူး'] = df['ဂုဏ်ထူး'].apply(count_distinctions)
        
        # --- ဘာသာရပ်အလိုက် Column များ ခွဲထုတ်ခြင်း ("သမိုင်း" ကို "ဘောဂဗေဒ" ရှေ့သို့ ပြောင်းထားပါသည်) ---
        subject_list = ["မြန်မာစာ", "အင်္ဂလိပ်စာ", "သင်္ချာ", "ဓာတုဗေဒ", "ရူပဗေဒ", "ဇီဝဗေဒ", "ပထဝီဝင်", "သမိုင်း", "ဘောဂဗေဒ"]
        
        for sub in subject_list:
            if sub == "ဓာတုဗေဒ":
                df["ဓါတုဗေဒ"] = df['ဂုဏ်ထူး'].apply(lambda x: "✓" if ("ဓာတုဗေဒ" in str(x) or "ဓါတုဗေဒ" in str(x)) else "")
            else:
                df[sub] = df['ဂုဏ်ထူး'].apply(lambda x: "✓" if sub in str(x) else "")
        
        # Column အစီအစဉ်သစ် သတ်မှတ်ခြင်း 
        cols_order = ['အက္ခရာ', 'ခုံအမှတ်', 'အမည်', 'ရလဒ်', 'ဂုဏ်ထူး', 'စုစုပေါင်း ဂုဏ်ထူး', 
                      'မြန်မာစာ', 'အင်္ဂလိပ်စာ', 'သင်္ချာ', 'ဓါတုဗေဒ', 'ရူပဗေဒ', 'ဇီဝဗေဒ', 
                      'ပထဝီဝင်', 'သမိုင်း', 'ဘောဂဗေဒ']
        df = df.reindex(columns=cols_order)
        
        # --- Text အဖြစ်ဖြစ်နေသော ဂဏန်းများကို Number အဖြစ်ပြောင်းလဲခြင်း ---
        df['ခုံအမှတ်'] = pd.to_numeric(df['ခုံအမှတ်'], errors='coerce')
        df['စုစုပေါင်း ဂုဏ်ထူး'] = pd.to_numeric(df['စုစုပေါင်း ဂုဏ်ထူး'], errors='coerce')
        
        filter_mode = self.filter_var.get()
        df_pass = df[df['ရလဒ်'] == 'အောင်မြင်']
        df_fail = df[df['ရလဒ်'] == 'ကျရှုံး']
        
        filename = default_filename
        if filter_mode == "pass":
            filename = default_filename.replace(".xlsx", "_အောင်စာရင်းသီးသန့်.xlsx")
        elif filter_mode == "fail":
            filename = default_filename.replace(".xlsx", "_ကျရှုံးစာရင်းသီးသန့်.xlsx")
            
        # --- Excel Layout ကို လိုအပ်သလို Format ချရန် Helper Function ---
        def apply_excel_formatting(writer):
            workbook = writer.book
            for sheet_name in workbook.sheetnames:
                worksheet = workbook[sheet_name]
                
                # Font, အလယ်ညှိခြင်းနှင့် Border ပုံစံများ သတ်မှတ်ခြင်း
                pyidaungsu_font = Font(name='Pyidaungsu', size=11)
                center_align = Alignment(horizontal='center', vertical='center')
                left_align = Alignment(horizontal='left', vertical='center')
                thin_border = Border(left=Side(style='thin'), right=Side(style='thin'), 
                                     top=Side(style='thin'), bottom=Side(style='thin'))
                
                # ခေါင်းစဉ် (Top Row) ကို Freeze လုပ်ခြင်း
                worksheet.freeze_panes = 'A2'
                
                # Cell တိုင်းကို လိုက်လံပြင်ဆင်ခြင်း
                for row in worksheet.iter_rows():
                    for cell in row:
                        cell.font = pyidaungsu_font
                        cell.border = thin_border
                        
                        # "အမည်" စာတိုင် (Column C) ကိုသာ ဘယ်ဘက်ကပ်မည်၊ ကျန်တာအားလုံး (အမှန်ခြစ် ✓ အပါအဝင်) အလယ်ညှိမည်
                        if cell.column == 3:
                            cell.alignment = left_align
                        else:
                            cell.alignment = center_align

        # --- [PREVENT LOCK CONTROL & SAVE] ---
        while True:
            try:
                # Format များပါဝင်အောင် pd.ExcelWriter ဖြင့် openpyxl ကိုအသုံးပြု၍ သိမ်းမည်
                with pd.ExcelWriter(filename, engine='openpyxl') as writer:
                    if filter_mode == "pass":
                        df_pass.to_excel(writer, sheet_name='အောင်စာရင်း', index=False)
                    elif filter_mode == "fail":
                        df_fail.to_excel(writer, sheet_name='ကျရှုံးစာရင်း', index=False)
                    else:
                        df_pass.to_excel(writer, sheet_name='အောင်စာရင်း', index=False)
                        df_fail.to_excel(writer, sheet_name='ကျရှုံးစာရင်း', index=False)
                    
                    # အထက်ပါ Helper Function ကိုခေါ်၍ ဖိုင်တစ်ခုလုံးကို Format ချမည်
                    apply_excel_formatting(writer)
                break 
            except PermissionError:
                from tkinter import messagebox
                ans = messagebox.askretrycancel(
                    "ဖိုင်သိမ်းဆည်းရန် သတိပေးချက်",
                    f"⚠️ အန်ကယ်ခင်ဗျာ... သိမ်းဆည်းမည့် Excel ဖိုင်ကို ဖွင့်ထားမိပုံရပါတယ်!\n\n"
                    f"ဖိုင်အမည်: {os.path.basename(filename)}\n\n"
                    f"ကျေးဇူးပြု၍ ဖွင့်ထားသော Excel Window ကို ပိတ်ပေးပြီးမှ 'Retry' ကို နှိပ်ပါ။\n"
                    f"(အကယ်၍ အစကနေ ပြန်လုပ်ချင်ပါက 'Cancel' ကို နှိပ်နိုင်ပါတယ်)"
                )
                if not ans:
                    self.log("\n❌ အန်ကယ်က ဖိုင်သိမ်းခြင်းကို ဖျက်သိမ်းလိုက်သဖြင့် လုပ်ငန်းကို အမှားမရှိ ရပ်တန့်လိုက်ပါပြီ။")
                    return
            except Exception as e:
                from tkinter import messagebox
                messagebox.showerror("Error", f"ဖိုင်သိမ်းဆည်းရာတွင် အခြားအမှားတစ်ခုရှိနေပါသည်- {e}")
                return
                
        self.output_file_to_open = filename 
        self.log(f"📝 ဖိုင်သိမ်းဆည်းပြီးရာနေရာ- output/{os.path.basename(filename)}")
        self.log("👉 (အပေါ်က ဖိုင်အမည်စာသားကို နှစ်ချက်ဆင့်နှိပ်ပြီး တိုက်ရိုက်ဖွင့်နိုင်ပါသည်)")

    def open_excel_file_event(self, event):
        if self.output_file_to_open and os.path.exists(self.output_file_to_open):
            try:
                os.startfile(self.output_file_to_open)
            except AttributeError:
                subprocess.call(['open', self.output_file_to_open])
            except Exception as e:
                messagebox.showerror("Error", f"ဖိုင်ဖွင့်မရပါ- {e}")

    def log(self, message):
        self.log_box.insert(END, message)
        self.log_box.yview(END)

    def stop_process(self):
        if self.is_running:
            self.is_running = False
            self.log("\n🛑 အန်ကယ် တောင်းဆိုမှုကြောင့် လုပ်ငန်းကို ရပ်တန့်နေပါသည်... စောင့်ဆိုင်းပေးပါ...")

    def start_process_thread(self):
        self.is_running = True
        threading.Thread(target=self.run_automation, daemon=True).start()

    def run_automation(self):
        opt = self.opt_var.get()
        target_url = self.ent_url.get().strip()
        
        if not target_url:
            messagebox.showerror("Error", "ဝက်ဘ်ဆိုက် URL လိပ်စာ ဖြည့်သွင်းပေးပါ!")
            return
            
        self.btn_start.config(state=DISABLED)
        self.btn_stop.config(state=NORMAL)
        self.log_box.delete(0, END)
        self.output_file_to_open = ""
        
        options = webdriver.ChromeOptions()
        options.add_argument('--headless')
        options.add_argument('--ignore-certificate-errors')
        
        results = []
        out_file = "အောင်စာရင်း_ရလဒ်.xlsx"
        
        # ----------------------------------------------------
        # OPTION 1: Excel စစ်ခြင်း
        # ----------------------------------------------------
        if opt == "1":
            if not self.file_path or not self.sheet_name:
                messagebox.showerror("Error", "Excel ဖိုင် နှင့် Sheet ကို အရင်ရွေးချယ်ပေးပါ!")
                self.btn_start.config(state=NORMAL)
                self.btn_stop.config(state=DISABLED)
                return
            
            self.lbl_status.config(text="Excel ဖိုင်ဖြင့် စစ်ဆေးနေပါသည်...", fg="orange")
            df_input = pd.read_excel(self.file_path, sheet_name=self.sheet_name)
            
            if 'အက္ခရာ' not in df_input.columns or 'ခုံအမှတ်' not in df_input.columns:
                messagebox.showerror("Error", "Column အမည်များ မမှန်ကန်ပါ။")
                self.btn_start.config(state=NORMAL)
                self.btn_stop.config(state=DISABLED)
                return
            
            out_file = self.file_path.replace(".xlsx", f"_{self.sheet_name}_checked.xlsx")
            driver = webdriver.Chrome(options=options)
            
            for index, row in df_input.iterrows():
                if not self.is_running: break
                
                p = str(row['အက္ခရာ']).strip()
                n = str(row['ခုံအမှတ်']).strip()
                if p == 'nan' or n == 'nan': continue
                
                n_mm = self.convert_to_myanmar_num(n)
                res, name, dist = self.check_single_roll(driver, target_url, p, n_mm)
                
                results.append({'အက္ခရာ': p, 'ခုံအမှတ်': n, 'အမည်': name, 'ရလဒ်': res, 'ဂုဏ်ထူး': dist})
                self.log(f"➜ {p} {n_mm} -> {name} | {res} ({dist})")
                if res == "Error (စာမျက်နှာမပွင့်သေးပါ)": break
                
            driver.quit()

        # ----------------------------------------------------
        # OPTION 2: စာစစ်ဌာနတစ်ခုလုံးစစ်ခြင်း
        # ----------------------------------------------------
        elif opt == "2":
            prefix = self.ent_prefix.get().strip()
            if not prefix:
                messagebox.showerror("Error", "ခုံနံပါတ် အက္ခရာ ဖြည့်ပေးပါ!")
                self.btn_start.config(state=NORMAL)
                self.btn_stop.config(state=DISABLED)
                return
                
            self.lbl_status.config(text="စာစစ်ဌာနတစ်ခုလုံး ရှာဖွေနေပါသည်...", fg="orange")
            out_file = f"စာစစ်ဌာန_{prefix}_ရလဒ်.xlsx"
            driver = webdriver.Chrome(options=options)
            current_num = 1
            failures = 0
            
            while failures < 15:
                if not self.is_running: break
                
                n_mm = self.convert_to_myanmar_num(current_num)
                res, name, dist = self.check_single_roll(driver, target_url, prefix, n_mm)
                if res in ["အောင်မြင်", "ကျရှုံး"]:
                    results.append({'အက္ခရာ': prefix, 'ခုံအမှတ်': current_num, 'အမည်': name, 'ရလဒ်': res, 'ဂုဏ်ထူး': dist})
                    self.log(f"➜ {prefix} {n_mm} -> {name} | {res} ({dist})")
                    failures = 0
                elif res == "Error (စာမျက်နှာမပွင့်သေးပါ)":
                    self.log("⚠️ ဝက်ဘ်ဆိုက်စာမျက်နှာ မပွင့်သေးပါ သို့မဟုတ် ဝင်ရောက်ရခက်ခဲနေပါသည်။")
                    break
                else:
                    failures += 1
                current_num += 1
                
            driver.quit()

        # ----------------------------------------------------
        # OPTION 3 & 4: အပိုင်းအခြားအလိုက် စစ်ခြင်း
        # ----------------------------------------------------
        elif opt in ["3", "4"]:
            prefix_raw = self.ent_prefix.get().strip()
            try:
                start_n = int(self.ent_start.get().strip())
                end_n = int(self.ent_end.get().strip())
            except:
                messagebox.showerror("Error", "ဂဏန်း အပိုင်းအခြား မှန်ကန်စွာ ဖြည့်ပေးပါ!")
                self.btn_start.config(state=NORMAL)
                self.btn_stop.config(state=DISABLED)
                return
                
            prefixes = [p.strip() for p in prefix_raw.split(",") if p.strip()]
            if not prefixes:
                messagebox.showerror("Error", "ခုံနံပါတ် အက္ခရာ ဖြည့်ပေးပါ!")
                self.btn_start.config(state=NORMAL)
                self.btn_stop.config(state=DISABLED)
                return
                
            self.lbl_status.config(text="အပိုင်းအခြားအလိုက် စစ်ဆေးနေပါသည်...", fg="orange")
            out_file = f"ရလဒ်_အပိုင်းအခြား_{start_n}_to_{end_n}.xlsx"
            driver = webdriver.Chrome(options=options)
            is_error = False
            
            for p in prefixes:
                if not self.is_running or is_error: break
                self.log(f"--- အက္ခရာ {p} ကို စတင်စစ်ဆေးခြင်း ---")
                for i in range(start_n, end_n + 1):
                    if not self.is_running: break
                    
                    n_mm = self.convert_to_myanmar_num(i)
                    res, name, dist = self.check_single_roll(driver, target_url, p, n_mm)
                    results.append({'အက္ခရာ': p, 'ခုံအမှတ်': i, 'အမည်': name, 'ရလဒ်': res, 'ဂုဏ်ထူး': dist})
                    self.log(f"➜ {p} {n_mm} -> {name} | {res} ({dist})")
                    if res == "Error (စာမျက်နှာမပွင့်သေးပါ)":
                        is_error = True
                        break
                    
            driver.quit()

        # ဖိုင်သိမ်းဆည်းခြင်း
        self.save_filtered_excel(results, out_file)
        
        if not self.is_running:
            self.lbl_status.config(text="လုပ်ဆောင်ချက်ကို ရပ်တန့်လိုက်ပါပြီ 🛑", fg=self.danger_color)
        else:
            self.lbl_status.config(text="လုပ်ဆောင်ချက် ပြီးဆုံးပါပြီ ✅", fg=self.accent_color)
            
        self.is_running = False
        self.btn_start.config(state=NORMAL)
        self.btn_stop.config(state=DISABLED)

if __name__ == "__main__":
    root = Tk()
    app = ExamCheckerApp(root)
    root.mainloop()