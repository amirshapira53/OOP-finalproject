from colorama import Fore, Style
from MainController import MainController

def main():
    # יצירת ה-Controller המרכזי והפעלת לולאת ה-REPL
    app = MainController()
    app.run_repl()

if __name__ == "__main__":
    main()