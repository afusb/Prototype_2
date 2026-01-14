import tkinter
from tkinter import messagebox
import os
import json
import re
import math
import datetime

class FinanceCalculatorApp(tkinter.Tk):
    def __init__(self):
        super().__init__()

        # Window Configuration
        self.title("GUI Calculator")
        self.geometry("700x450")
        self.resizable(False, False) # Resizing is disabled to prevent the grid layout from breaking.
        self.configure(bg="#F0F0F0")

        # Data Management
        self.user_input_display = ""
        self.display_var = tkinter.StringVar() # Using a StringVar here so the UI syncs with the user input
        self.history_file = "calc_history.json"

        # Initialization
        self.setup_display()
        self.setup_buttons()
        self.update_history_label()

    # ------------------------------------------------------------------------------------------------------------------------------------------
    # Screen Layout & design
    # ------------------------------------------------------------------------------------------------------------------------------------------
    
    def setup_display(self):
        top_frame = tkinter.Frame(self, bg="#F0F0F0")
        top_frame.pack(side=tkinter.TOP, fill="both", expand=True, pady=10)

        self.history_label = tkinter.Label(
            top_frame,
            text="",  
            font=("Segoe UI", 14),  
            anchor="e",           
            bg="#F0F0F0",
            fg="gray"               
        )

        self.history_label.pack(fill="x", padx=15)

        self.input_entry = tkinter.Entry(
            top_frame, 
            textvariable=self.display_var, 
            font=("Segoe UI", 32), 
            bd=0, 
            justify="right",
            bg="white",
            fg="black" 
        )
        self.input_entry.pack(expand=True, fill="both", padx=15)
        
        # Unbind keyboard events forces the user to press the GUI buttons for any input, preventing them from typing 
        # characters that might bypass the validation logic or crash the programme
        self.input_entry.bind("<Key>", lambda e: "break")

    def setup_buttons(self):
        button_frame = tkinter.Frame(self, bg="#F0F0F0")
        button_frame.pack(expand=True, fill="both", padx=10, pady=10)

        # Configuration of a 6-column grid 
        # Setting weights ensures the buttons expand evenly to fill the available space.
        for i in range(7):
            button_frame.columnconfigure(i, weight=1, uniform="cols")
        for i in range(4): 
            button_frame.rowconfigure(i, weight=1, uniform="rows")

        # Button Layout; did this manually rather than using a loop for greater control
        buttons = [
            # Row 0: Special/Main functions
            ("History", 0, 0, 3), ("Clear", 0, 3, 2), ("=", 0, 5, 2),

            # Row 1: Numbers 0 to 4 AND "+"
            ("0", 1, 0, 1), ("1", 1, 1, 1), ("2", 1, 2, 1), ("3", 1, 3, 1), ("4", 1, 4, 1), ("+", 1, 5, 1), ("x^n", 1, 6, 1),
            
            # Row 2: Numbers 5 to 9 AND "-"
            ("5", 2, 0, 1), ("6", 2, 1, 1), ("7", 2, 2, 1), ("8", 2, 3, 1), ("9", 2, 4, 1), ("-", 2, 5, 1), ("√", 2, 6, 1),

            # Row 3: Operators
            (".", 3, 0, 1), ("(", 3, 1, 1), (")", 3, 2, 1), ("x", 3, 3, 1), ("/", 3, 4, 1), ("%", 3, 5, 1), ("DELETE", 3, 6, 1),
        ]

        for item in buttons:
            # Unpacking the tuple to handle the variable arguments
            text = item[0]
            row = item[1]
            column = item[2]
            span = item[3]
            
            self.create_button(button_frame, text, row, column, span)

    def create_button(self, parent, text, row, column, colspan):
        
        bg_color = "#F7F7F7" 

        tkinter.Button(
            parent,
            text=text,
            font=("Segoe UI", 12, "bold"),
            bg=bg_color,
            fg="black", 
            bd=1,       
            relief="raised",
            command=lambda: self.on_click(text)
        ).grid(row=row, column=column, columnspan=colspan, sticky="nsew", padx=3, pady=3)

    # ------------------------------------------------------------------------------------------------------------------------------------------
    # User interaction Logic
    # ------------------------------------------------------------------------------------------------------------------------------------------

    def on_click(self, button_text):
        # A central routing function is used here instead of individual functions for each button to adhere to the don't repeat yourself principle
        if button_text == "=":
            self.calculate()
        elif button_text == "Clear":
            self.clear_screen()
        elif button_text == "DELETE":
            self.backspace()
        elif button_text == "History":
            self.show_history()
        elif button_text == "√":      
            self.add_to_expression("√(")
        elif button_text == "x^n":    
            self.add_to_expression("^")
        else:
            self.add_to_expression(button_text)

    def add_to_expression(self, val):
        self.user_input_display += str(val)
        self.display_var.set(self.user_input_display) # Updates display based on user input

    def clear_screen(self):
        self.user_input_display = ""
        self.display_var.set("")

    def backspace(self):
        self.user_input_display = self.user_input_display[:-1]
        self.display_var.set(self.user_input_display) 

    # ------------------------------------------------------------------------------------------------------------------------------------------
    # Backend processing
    # ------------------------------------------------------------------------------------------------------------------------------------------

    def calculate(self):
        raw_text = self.user_input_display
        try:
            # Added a regex allow list to ensure only numbers and math operators are processed, preventing code injection
            if not re.match(r'^[\d\+\-\/\.\%\(\)\s\^√x]+$', raw_text):
                 self.display_var.set("Invalid Input")
                 return

            # Pre-processing:
            # Changing signs being displayed to user (UI) to what python can interpet for correct mathematical evaluation.
            clean_text = raw_text.replace("%", "/100")
            clean_text = clean_text.replace("√", "math.sqrt")
            clean_text = clean_text.replace("x", "*")
            clean_text = clean_text.replace("^", "**")
            

            result = eval(clean_text)
            
            # Rounding is applied to handle floating point inaccuracies (for example 0.1 + 0.2 != 0.3000004)
            final_result = round(result, 4)
            
            self.display_var.set(str(final_result))
            self.user_input_display= str(final_result)
            self.save_to_file(raw_text, final_result)

            self.update_history_label()

        except ZeroDivisionError:
            self.display_var.set("Error: Div by 0")
            self.user_input_display = ""
        except Exception as error_message:
            # Prevents the app from crashing on unexpected syntax errors 
            print(f"Error: {error_message}")
            self.display_var.set("Error")
            self.user_input_display = ""

    def save_to_file(self, op, res):
        # Create new entry to send to calc_history file (see why JSON over other alternatives in report)  
        new_entry = {
            "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "calc": op,
            "result": res
        }
        try:
            data = [] #Create empty list if new user
            if os.path.exists(self.history_file): #Check if "calc_history.json" already exists, if so use that old file
                with open(self.history_file, "r") as file: 
                    try:
                        data = json.load(file)
                    except:
                        data = [] # Resetting data if the old file is corrupt, will warn user with popup box
                        messagebox.showwarning(
                            "History File Error", 
                            "Unable to retrieve old history.\nThis calculation has been logged in a new history file.\n Please note that any calculations before this are likely unretrievable"
                        )
            
            data.append(new_entry)
            
            with open(self.history_file, "w") as file:
                json.dump(data, file, indent=4)
        except Exception as error_message: #If save fails, will print to terminal and tell user via pop up box
            print(f"Save Error: {error_message}")
            messagebox.showerror(
                "Save Failed", 
                f"An error occurred while saving your history:\n{error_message}"
            )

    def update_history_label(self):
        #Display for most recent complete calculation in JSON file
        try:
            if os.path.exists(self.history_file):
                with open(self.history_file, "r") as f:
                    data = json.load(f)
                    if data: # Check if list is not empty
                        last_entry = data[-1]
                        display_text = f"{last_entry['calc']} = {last_entry['result']}"
                        self.history_label.config(text=display_text)
        except Exception:
            pass # If file doesn't exist or is corrupt, just this function

    def show_history(self):
        # Used Toplevel window instead of messagebox here to allow the user to scroll through a long history of calculations 
        history_win = tkinter.Toplevel(self)
        history_win.title("History")
        history_win.geometry("400x350")
        
        text_area = tkinter.Text(history_win, font=("Courier", 10), height=15, width=45)
        text_area.pack(pady=10, padx=10)

        try:
            if os.path.exists(self.history_file):
                with open(self.history_file, "r") as file:
                    data = json.load(file)
                
                # Reversed the list so the user sees their most recent calculations at the top
                for item in reversed(data):
                    line = f"{item['timestamp']} | {item['calc']} = {item['result']}\n"
                    text_area.insert(tkinter.END, line)
            else:
                text_area.insert(tkinter.END, "No history found.")
        except:
            text_area.insert(tkinter.END, "Error reading file.")
            
        # Setting state to DISABLED ensures the history is read-only
        text_area.config(state=tkinter.DISABLED)

# When this file is run automatically open up calculator in new window
if __name__ == "__main__":
    app = FinanceCalculatorApp()
    app.mainloop()