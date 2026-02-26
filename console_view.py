import matplotlib.pyplot as plt
from colorama import init, Fore, Back, Style

init(autoreset=True)

class ConsoleView:
    def show_main_menu(self):
        print("\n" + "="*30)
        print(Style.BRIGHT + "  Personal Budget Manager")
        print("="*30)
        print("1. Add Expense")
        print("2. Add Income")
        print("3. Set Budget")
        print("4. View Transactions")
        print("5. View Expenses Graph")
        print("6. Account Balance")
        print("7. AI Financial Advisor")
        print("8. Reset Data")
        print("9. Exit")
        print("="*30)

    def print_title(self, text):
        """פונקציה חכמה להדפסת כותרות באותו עיצוב אחיד"""
        print("\n" + Back.WHITE + Fore.LIGHTBLUE_EX + Style.BRIGHT + f"       {text.upper()}       " + Style.RESET_ALL)

    def get_input(self, prompt):
        return input(prompt).strip()

    def show_message(self, text, color=Fore.WHITE):
        print(f"\n{color}{text}{Style.RESET_ALL}")

    def show_error(self, error_text):
        """מדפיס שגיאה מבלי לחכות לאישור המשתמש"""
        print(f"\n{Fore.RED}{Style.BRIGHT}{error_text}")

    def display_transactions(self, transactions):
        if not transactions:
            print("No transactions found.")
            return
            
        for t in transactions:
            if t.__class__.__name__ == 'Income':
                print(Fore.GREEN + str(t) + Style.RESET_ALL)
            else:
                print(Fore.RED + str(t) + Style.RESET_ALL)

    def show_bar_chart(self, category_totals):
        if not category_totals:
            self.show_message("No expenses to show in graph.", Fore.YELLOW)
            return

        categories = list(category_totals.keys())
        amounts = list(category_totals.values())
        total_expenses = sum(amounts)
        
        colors = ['red', 'blue', 'green', 'orange', 'purple', 'cyan']
        
        fig, ax = plt.subplots(figsize=(10, 6))
        bars = ax.bar(categories, amounts, color=colors[:len(categories)])
        
        for bar in bars:
            yval = bar.get_height()
            percentage = (yval / total_expenses) * 100
            ax.text(bar.get_x() + bar.get_width()/2, yval, f'{percentage:.1f}%', ha='center', va='bottom', fontsize=10, fontweight='bold')
            
        plt.title('Expenses by Category', fontsize=16)
        plt.xlabel('Categories', fontsize=12)
        plt.ylabel('Amount (ILS)', fontsize=12)
        plt.grid(axis='y', linestyle='--', alpha=0.7)
        plt.show()