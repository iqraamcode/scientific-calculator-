import tkinter as tk
from tkinter import messagebox
import math
import sqlite3
import sympy as sp

def run_calculator():
    root = tk.Tk()
    root.title("Calculator")

    e = tk.Entry(root, width=30, borderwidth=5, font=18)
    e.grid(row=0, column=0, columnspan=4, padx=10, pady=10)
    gg = tk.Label(root, text="iqraam's \ncalculator")

    gg.grid(row=1, column=2)

    # Global variables to store the first number and operation
    global f_num
    global operation
    f_num = 0
    operation = ""
    conn = sqlite3.connect("calculations.db")
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS calculations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                expression TEXT,
                result TEXT
                )""")
    conn.commit()


    # Functions
    def button_click(number):
        current = e.get()
        e.delete(0, tk.END)
        e.insert(0, str(current) + str(number))

    def button_clear():
        e.delete(0, tk.END)
    def button_clear_entry():
        current = e.get()   
        if current:  # Check if the entry is not empty
            e.delete(len(current) - 1, tk.END)


    def button_operation(op):
        global f_num, operation
        f_num = float(e.get())
        operation = op
        e.delete(0, tk.END)
    def button_ans():
        e.insert(tk.END, str(last_answer))

    def button_equals():
        global f_num, operation, last_answer

        if operation in ["sin", "cos", "tan", "n!"]:
            e.delete(0, tk.END)
            if operation == "sin":
                result = math.sin(math.radians(f_num))
            elif operation == "cos":
                result = math.cos(math.radians(f_num))
            elif operation == "tan":
                result = math.tan(math.radians(f_num))
            elif operation == "n!":
                result = math.factorial(int(f_num))
            last_answer = result
            full_expression = f"{operation}({f_num}) = {result}"
            e.insert(0, full_expression)
            save_to_db(full_expression, result)
        else:
            secondnumber = float(e.get())
            e.delete(0, tk.END)
            if operation == "+":
                result = f_num + secondnumber
            elif operation == "-":
                result = f_num - secondnumber
            elif operation == "*":
                result = f_num * secondnumber
            elif operation == "**":
                result = f_num ** secondnumber
            elif operation == "sqrt":
                result = f_num ** (1 / secondnumber)
            elif operation == "log":
                result = math.log(f_num, secondnumber)
            elif operation == "/":
                if secondnumber == 0:
                    result = "Error"  # Handle division by zero
                else:
                    result = f_num / secondnumber
            last_answer = result
            full_expression = f"{f_num} {operation} {secondnumber} = {result}"
            e.insert(0, full_expression)
            save_to_db(full_expression, result)

    def save_to_db(expression, result):
        c.execute("INSERT INTO calculations (expression, result) VALUES (?, ?)", (expression, str(result)))
        conn.commit()

    def show_history():
        history_window = tk.Toplevel(root)
        history_window.title("Calculation History")

        # Fetch all records
        c.execute("SELECT * FROM calculations")
        records = c.fetchall()

        if not records:
            tk.Label(history_window, text="No calculations yet!").pack(pady=10)
            return

        # Display records
        text_area = tk.Text(history_window, wrap=tk.WORD, width=50, height=20)
        for record in records:
            text_area.insert(tk.END, f"{record[1]} = {record[2]}\n")
        text_area.pack(padx=10, pady=10)
        def clear_history():
            c.execute("DELETE FROM calculations")
            conn.commit()
            text_area.delete(1.0, tk.END)
            text_area.insert(tk.END, "History cleared!")

        clear_button = tk.Button(history_window, text="Clear History", command=clear_history)
        clear_button.pack(pady=5)

        

    # Function to open quadratic solver
    def open_quadratic_solver():
        def solve_quadratic(a, b, c):
            if a == 0:
                return "Not a quadratic equation (a cannot be 0)"
            discriminant = b**2 - 4 * a * c
            if discriminant < 0:
                return "No real roots"
            elif discriminant == 0:
                root = -b / (2 * a)
                return f"One real root: {root:.2f}"
            else:
                root1 = (-b + math.sqrt(discriminant)) / (2 * a)
                root2 = (-b - math.sqrt(discriminant)) / (2 * a)
                return f"Root 1: {root1:.2f}, Root 2: {root2:.2f}"

        # Pop-up window for quadratic solver
        solver_window = tk.Toplevel(root)
        solver_window.title("Quadratic Equation Solver")

        tk.Label(solver_window, text="Enter coefficient a:").grid(row=0, column=0, padx=10, pady=5)
        a_entry = tk.Entry(solver_window)
        a_entry.grid(row=0, column=1, padx=10, pady=5)

        tk.Label(solver_window, text="Enter coefficient b:").grid(row=1, column=0, padx=10, pady=5)
        b_entry = tk.Entry(solver_window)
        b_entry.grid(row=1, column=1, padx=10, pady=5)

        tk.Label(solver_window, text="Enter coefficient c:").grid(row=2, column=0, padx=10, pady=5)
        c_entry = tk.Entry(solver_window)
        c_entry.grid(row=2, column=1, padx=10, pady=5)

        def solve_button_clicked():
            try:
                a = float(a_entry.get())
                b = float(b_entry.get())
                c = float(c_entry.get())
                result = solve_quadratic(a, b, c)
                result_label.config(text=result)
            except ValueError:
                messagebox.showerror("Error", "Please enter valid numbers")

        solve_button = tk.Button(solver_window, text="Solve", command=solve_button_clicked)
        solve_button.grid(row=3, column=0, columnspan=2, pady=10)

        result_label = tk.Label(solver_window, text="")
        result_label.grid(row=4, column=0, columnspan=2, pady=10)
    #integration popup
    
    def open_integration_tool():
        def integrate_function():
            func_str = entry_function.get()
            lower_limit = entry_lower_limit.get()
            upper_limit = entry_upper_limit.get()

            x = sp.symbols('x')
            try:
                f = sp.sympify(func_str)

                if lower_limit and upper_limit:
                    lower_limit = float(lower_limit)
                    upper_limit = float(upper_limit)
                    integral = sp.integrate(f, (x, lower_limit, upper_limit))
                    save_to_db(f"the area under the curve of {f} is", integral)
                else:
                    integral = sp.integrate(f, x)
                    save_to_db(f"integral of {f} is", integral)

                result_label.config(text=f"Result: {integral}")
            except Exception as e:
                messagebox.showerror("Error", f"An error occurred: {str(e)}")

        integration_window = tk.Toplevel(root)
        integration_window.title("Symbolic Integration")

        tk.Label(integration_window, text="Enter the function f(x):").grid(row=0, column=0, padx=5, pady=5)
        entry_function = tk.Entry(integration_window, width=30)
        entry_function.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(integration_window, text="Lower limit (optional):").grid(row=1, column=0, padx=5, pady=5)
        entry_lower_limit = tk.Entry(integration_window, width=3)
        entry_lower_limit.grid(row=1, column=1, padx=5, pady=5, sticky="w")

        tk.Label(integration_window, text="Upper limit (optional):").grid(row=2, column=0, padx=5, pady=5)
        entry_upper_limit = tk.Entry(integration_window, width=3)
        entry_upper_limit.grid(row=2, column=1, padx=5, pady=5, sticky="w")

        button_integrate = tk.Button(integration_window, text="Integrate", command=integrate_function)
        button_integrate.grid(row=3, column=0, columnspan=2, pady=10)

        result_label = tk.Label(integration_window, text="Result: ")
        result_label.grid(row=4, column=0, columnspan=2, padx=5, pady=5)


    # Define buttons
    button1 = tk.Button(root, text="1", padx=20, pady=10, command=lambda: button_click(1))
    button2 = tk.Button(root, text="2", padx=20, pady=10, command=lambda: button_click(2))
    button3 = tk.Button(root, text="3", padx=20, pady=10, command=lambda: button_click(3))
    button4 = tk.Button(root, text="4", padx=20, pady=10, command=lambda: button_click(4))
    button5 = tk.Button(root, text="5", padx=20, pady=10, command=lambda: button_click(5))
    button6 = tk.Button(root, text="6", padx=20, pady=10, command=lambda: button_click(6))
    button7 = tk.Button(root, text="7", padx=20, pady=10, command=lambda: button_click(7))
    button8 = tk.Button(root, text="8", padx=20, pady=10, command=lambda: button_click(8))
    button9 = tk.Button(root, text="9", padx=20, pady=10, command=lambda: button_click(9))
    button0 = tk.Button(root, text="0", padx=20, pady=10, command=lambda: button_click(0))

    button_add = tk.Button(root, text="+", padx=20, pady=10, command=lambda: button_operation("+"))
    button_subtract = tk.Button(root, text="-", padx=20, pady=10, command=lambda: button_operation("-"))
    button_multiply = tk.Button(root, text="*", padx=20, pady=10, command=lambda: button_operation("*"))
    button_divide = tk.Button(root, text="/", padx=20, pady=10, command=lambda: button_operation("/"))
    button_powers = tk.Button(root, text="^", padx=20, pady=10, command=lambda: button_operation("**"))
    button_square = tk.Button(root, text="√", padx=20, pady=10, command=lambda: button_operation("sqrt"))
    button_sin = tk.Button(root, text="sin()", padx=10, pady=10, command=lambda: button_operation("sin"))
    button_cos = tk.Button(root, text="cos()", padx=10, pady=10, command=lambda: button_operation("cos"))
    button_tan = tk.Button(root, text="tan()", padx=10, pady=10, command=lambda: button_operation("tan"))
    button_log = tk.Button(root, text="log(base)", padx=0.5, pady=10, command=lambda: button_operation("log"))
    button_equals = tk.Button(root, text="=", padx=20, pady=10, command=button_equals)
    button_clear_entry = tk.Button(root, text="CE", padx=15, pady=10, command=button_clear_entry)
    button_clear = tk.Button(root, text="Clear", padx=9, pady=10, command=button_clear)
    button_quadratic = tk.Button(root, text="poly \nsolver", padx=7, pady=0.1, command=open_quadratic_solver)
    button_factorial = tk.Button(root, text="n!", padx=20, pady=10, command=lambda: button_operation("n!"))
    button_integrationmainb = tk.Button(root, text="integrate", padx=1, pady=10, command=open_integration_tool)
    button_history = tk.Button(root, text="History", padx=2, pady=10, command=show_history)
    button_ans = tk.Button(root, text="ANS", padx=20, pady=10, command=button_ans)
    # Place buttons on the screen
   
    button_clear.grid(row=1, column=0)       
    button_clear_entry.grid(row=1, column=1)  
    button_square.grid(row=8, column=1)      

    button1.grid(row=5, column=0)  
    button2.grid(row=5, column=1)  
    button3.grid(row=5, column=2)  

    button4.grid(row=4, column=0)  
    button5.grid(row=4, column=1)
    button6.grid(row=4, column=2)  

    button7.grid(row=3, column=0)
    button8.grid(row=3, column=1) 
    button9.grid(row=3, column=2)  

    button0.grid(row=6, column=1)  

    button_add.grid(row=6, column=0)    
    button_equals.grid(row=6, column=2)

    button_subtract.grid(row=7, column=0)  
    button_multiply.grid(row=7, column=1)  
    button_divide.grid(row=7, column=2)   
    button_powers.grid(row=8, column=0)   
    button_log.grid(row=8, column=2)       
    button_sin.grid(row=9, column=0)      
    button_cos.grid(row=9, column=1)     
    button_tan.grid(row=9, column=2)      
    button_quadratic.grid(row=10, column=0)  
    button_factorial.grid(row=10, column=1)  
    button_integrationmainb.grid(row=10, column=2) 
    button_history.grid(row=11, column=0)
    button_ans.grid(row=11, column=1)

    

    # Run the main loop
    root.mainloop()


# Run the calculator app
if __name__ == "__main__":
    run_calculator()
