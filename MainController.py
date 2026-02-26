import sys
from colorama import Fore, Style

# מייבאים את כל הקלאסים מהקבצים הנפרדים שלהם
from DatabaseManager import DatabaseManager
from Income import Income
from Expense import Expense
from console_view import ConsoleView
from ai_service import ask_local_ai

def add_separator(func):
    def wrapper(self):
        # 1. פעולה לפני שהפונקציה רצה: מדפיס קו עליון
        print(Fore.YELLOW + "\n" + "-"*40 + Style.RESET_ALL)
        
        # 2. מריץ את הפונקציה המקורית
        func(self)
        
        # 3. פעולה אחרי שהפונקציה רצה: מדפיס קו תחתון
        print(Fore.YELLOW + "-"*40 + "\n" + Style.RESET_ALL)
    return wrapper

class MainController:
    def __init__(self):
        self.db = DatabaseManager()
        self.view = ConsoleView()
        #פוינטר לפונקציה
        self.menu_actions = {
            '1': self.handle_add_expense,
            '2': self.handle_add_income,
            '3': self.handle_set_budget,
            '4': self.handle_view_transactions,
            '5': self.handle_show_graph,
            '6': self.handle_calculate_balance,
            '7': self.handle_ai_chat,
            '8': self.handle_reset_data,
            '9': self.exit_app
        }

    def run_repl(self):
        while True:
            self.view.show_main_menu()
            choice = self.view.get_input("Enter your choice (1-9): ")
            #get - מובנת בפיתון שמחפשת במילון ומחזירה none אם לא מצאה כלום.
            action = self.menu_actions.get(choice)
            if action:
                action()
            else:
                self.view.show_error("Invalid value! Please enter a valid menu option.")

    def get_financial_summary(self):
        #פונקציית עזר לחישוב נתונים פיננסים
        transactions = self.db.get_all_transactions()
        total_income = sum(t.get_value() for t in transactions if isinstance(t, Income))
        total_expense = sum(abs(t.get_value()) for t in transactions if isinstance(t, Expense))
        balance = total_income - total_expense
        return total_income, total_expense, balance

    @add_separator
    def handle_add_expense(self):
        while True:
            self.view.print_title("Add Expense")
            amount_str = self.view.get_input("Enter expense amount (Press 0 to return to the main menu): ")
            
            if amount_str == '0':
                break
                
            try:
                amount = float(amount_str)
                if amount < 0:
                     raise ValueError()
            except ValueError:
                self.view.show_error("Invalid value! Please enter a valid positive amount.")
                continue

            category = self.choose_category()
            if category == '0':
                break 

            self.db.add_transaction('Expense', amount, category)
            self.view.show_message("Expense added successfully!", Fore.GREEN)

    @add_separator
    def choose_category(self):
        categories = Expense.CATEGORIES
        while True:
            print("\nCategories:")
            #מתחיל את i מהספרה 1 במקום 0
            for i, cat in enumerate(categories, 1):
                print(f"{i}. {cat}")
                
            choice = self.view.get_input("Choose category number (or press Enter for 'Other', 0 to cancel): ")
            
            if choice == '0':
                return '0'
            if choice == '':
                self.view.show_message("No category entered, defaulting to 'Other'.", Fore.YELLOW)
                return 'Other'
            
                #בדיקה האם המשתמש הזין תו שהוא מספר.
            if choice.isdigit():
                idx = int(choice) - 1
                if 0 <= idx < len(categories):
                    return categories[idx]
            
            self.view.show_error("Invalid category! Please enter a valid number.")

    @add_separator
    def handle_add_income(self):
        while True:
            self.view.print_title("Add Income")
            amount_str = self.view.get_input("Enter income amount (Press 0 to return to the main menu): ")
            if amount_str == '0':
                break
            try:
                amount = float(amount_str)
                if amount < 0:
                     raise ValueError()
                
                self.db.add_transaction('Income', amount, 'Income')
                
                total_inc, total_exp, balance = self.get_financial_summary()
                
                success_msg = f"Income added successfully!\nTotal Income: {total_inc} ILS | Remaining Balance: {balance} ILS"
                self.view.show_message(success_msg, Fore.GREEN)
                
            except ValueError:
                self.view.show_error("Invalid value! Please enter a valid positive amount.")

    def handle_set_budget(self):
        while True:
            self.view.print_title("Set Budget")
            current_budget = self.db.get_budget()
            print(f"Current Budget: {current_budget} ILS")
            amount_str = self.view.get_input("Enter new target budget (Press -1 to return to the main menu): ")
            
            if amount_str == '-1':
                break
            try:
                amount = float(amount_str)
                if amount < 0:
                    raise ValueError()
                
                self.db.set_budget(amount)
                self.view.show_message(f"Input received successfully, your new budget ceiling is {amount} ILS.", Fore.BLUE)
            except ValueError:
                self.view.show_error("Invalid value! Please enter a valid positive amount or 0.")
    
    @add_separator            
    def handle_view_transactions(self):
            self.view.print_title("View Transactions")
            transactions = self.db.get_all_transactions()
            self.view.display_transactions(transactions)
            
            total_inc, total_exp, _ = self.get_financial_summary()
            
            summary_msg = f"\n--- SUMMARY ---\nTotal Income: {total_inc} ILS | Total Expenses: {total_exp} ILS"
            self.view.show_message(summary_msg, Fore.CYAN)
            
            while True:
                opt = self.view.get_input("\nPress 0 to return to the main menu: ")
                if opt == '0':
                    break
                else:
                    self.view.show_error("Invalid input! Only '0' is accepted.")

    def handle_show_graph(self):
        self.view.print_title("View Expenses Graph")
        transactions = self.db.get_all_transactions()
        category_totals = {}
        
        for t in transactions:
            #בדיקה האם אובייקט שייך למחלקה
            if isinstance(t, Expense):
                #abs פונקציית ערך מוחלט
                val = abs(t.get_value())
                
                # --- התיקון כאן ---
                # אם הקטגוריה היא None (ריקה), נחליף אותה במילה "Unknown"
                cat_name = t.category if t.category else "Unknown"
                
                category_totals[cat_name] = category_totals.get(cat_name, 0) + val
                # -----------------
                
        # הגרף נפתח פעם אחת בלבד מחוץ ללולאת החזרה
        self.view.show_bar_chart(category_totals)
        
        while True:
            opt = self.view.get_input("\nPress 0 to return to the main menu: ")
            if opt == '0':
                break
            else:
                self.view.show_error("Invalid input! Only '0' is accepted.")

    def handle_calculate_balance(self):
        self.view.print_title("Account Status")
        
        transactions = self.db.get_all_transactions()
        budget = self.db.get_budget()
        
        total_income = 0.0
        total_expense = 0.0
        
        for t in transactions:
            if isinstance(t, Income):
                total_income += t.get_value()
            elif isinstance(t, Expense):
                total_expense += abs(t.get_value())
        
        balance = total_income - total_expense
        
        if balance >= 0:
            self.view.show_message(f"You have {balance} ILS total in your account.", Fore.CYAN)
        else:
            self.view.show_message(f"Watch out! You are in a negative balance of {balance} ILS.", Fore.RED)

        if budget > 0:
            utilized_percent = (total_expense / budget) * 100
            left_in_budget = budget - total_expense
            
            if utilized_percent >= 100:
                msg = f"You exceeded your budget by {abs(left_in_budget)} ILS."
                self.view.show_message(msg, Fore.RED)
            elif utilized_percent >= 80:
                msg = f"Watch out, you are approaching your limit - you have used {utilized_percent:.1f}% of your budget, you have {left_in_budget} ILS left to spend from your budget."
                self.view.show_message(msg, Fore.YELLOW)
            else:
                msg = f"Great job! You are meeting your goals. You have {left_in_budget} ILS left until you exceed your budget."
                self.view.show_message(msg, Fore.GREEN)
        else:
            self.view.show_message(f"Current budget target is 0 ILS.", Fore.WHITE)

        while True:
            opt = self.view.get_input("\nPress 0 to return to the main menu: ")
            if opt == '0':
                break
            else:
                self.view.show_error("Invalid input! Only '0' is accepted.")

    def handle_ai_chat(self):
        while True:
            self.view.print_title("AI Financial Advisor")
            question = self.view.get_input("Ask (Press 0 to return to the main menu): ")
            if question == '0':
                break
            print("\nThinking...\n")
            response_generator = ask_local_ai(question)
            for chunk in response_generator:
                print(chunk, end='', flush=True)
            print("\n")

    def handle_reset_data(self):
        while True:
            self.view.print_title("Reset Data")
            print(f"\n{Fore.RED}Warning! You are about to delete your data! Are you sure?{Style.RESET_ALL}")
            choice = self.view.get_input("Press '1' to confirm, '0' to return to the main menu: ")
            
            if choice == '1':
                self.db.reset_data()
                self.view.show_message("Data deleted successfully.", Fore.GREEN)
                
                while True:
                    opt = self.view.get_input("\nPress 0 to return to the main menu: ")
                    if opt == '0':
                        return 
                    else:
                        self.view.show_error("Invalid input! Only '0' is accepted.")
            elif choice == '0':
                break
            else:
                self.view.show_error("Invalid choice!")

    def exit_app(self):
        self.view.show_message("Goodbye!", Fore.CYAN)
        sys.exit()