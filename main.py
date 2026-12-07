"""Main entry point for the Productivity Management System."""

from storage import load_tasks, save_tasks
from tasks import add_task, delete_task, display_tasks, search_tasks, update_task


def show_menu():
    """Print the main application menu."""
    print("\n====================================")
    print("    PRODUCTIVITY MANAGEMENT SYSTEM")
    print("====================================")
    print("1. Add New Task")
    print("2. View All Tasks")
    print("3. Update Task")
    print("4. Delete Task")
    print("5. Search Task")
    print("6. View Productivity Report")
    print("7. Generate Charts")
    print("8. Exit")


def main():
    """Run the menu-driven productivity application loop."""
    tasks = load_tasks()

    while True:
        show_menu()
        try:
            choice = int(input("\nEnter your choice: ").strip())
        except ValueError:
            print("Invalid menu choice. Please enter a number from 1 to 8.")
            continue
        except (KeyboardInterrupt, EOFError):
            print("\nExiting Productivity Management System. Goodbye!")
            break

        if choice == 1:
            if add_task(tasks):
                save_tasks(tasks)
        elif choice == 2:
            display_tasks(tasks)
        elif choice == 3:
            if update_task(tasks):
                save_tasks(tasks)
        elif choice == 4:
            if delete_task(tasks):
                save_tasks(tasks)
        elif choice == 5:
            search_tasks(tasks)
        elif choice == 6:
            print("\nProductivity report will be connected in analytics.py.")
        elif choice == 7:
            print("\nCharts generator will be connected in analytics.py.")
        elif choice == 8:
            print("\nGoodbye! Keep tracking your productivity.")
            break
        else:
            print("Invalid menu choice. Please enter a number from 1 to 8.")


if __name__ == "__main__":
    main()
