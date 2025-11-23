import json


def load_expenses():
    try:
        with open("expenses.json", "r") as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading expenses: {e}")
        return []


def save_expenses(expenses):
    with open("expenses.json", "w") as f:
        json.dump(expenses, f, indent=4)


def add_expense(expenses):
    title = input("Enter expenses title: ")
    amount = float(input("Enter amount: "))
    category = input("Enter category: ")

    expense = {"title": title, "amount": amount, "category": category}
    expenses.append(expense)
    print("Expense added successfully!")


def view_expenses(expenses):
    if not expenses:
        print("No expenses found.")
        return

    for i, exp in enumerate(expenses):
        print(f"{i + 1}. {exp['title']} -  ₹{exp['amount']} ({exp['category']})")


def total_expense(expenses):
    total = sum(exp["amount"] for exp in expenses)
    print(f"\nTotal Expense: ₹{total}")


def main():
    expenses = load_expenses()

    while True:
        print("\n--- Expense Tracker Menu ---")
        print("1. Add Expense")
        print("2. View Expenses")
        print("3. Total Expense")
        print("4. Save & Exit")

        choice = input("Enter choice: ")

        if choice == "1":
            add_expense(expenses)
        elif choice == "2":
            view_expenses(expenses)
        elif choice == "3":
            total_expense(expenses)
        elif choice == "4":
            save_expenses(expenses)
            print("Data saved. Goodbye!")
            break
        else:
            print("Invalid choice. Try again.")


if __name__ == "__main__":
    main()
