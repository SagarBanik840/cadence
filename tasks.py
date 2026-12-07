"""Task management functions using plain Python lists, dictionaries, and try/except."""

from datetime import date, datetime

from storage import VALID_PRIORITIES, VALID_STATUSES


def validate_date(date_str):
    """Validate YYYY-MM-DD date format and return cleaned string."""
    cleaned = date_str.strip()
    if len(cleaned) != 10:
        raise ValueError("Date must be in YYYY-MM-DD format (e.g., 2026-12-08).")
    datetime.strptime(cleaned, "%Y-%m-%d")
    return cleaned


def validate_priority(text):
    """Validate High, Medium, or Low priority case-insensitively."""
    cleaned = text.strip().title()
    if cleaned not in VALID_PRIORITIES:
        raise ValueError("Priority must be High, Medium, or Low.")
    return cleaned


def validate_status(text):
    """Validate Pending, In Progress, or Completed status case-insensitively."""
    cleaned = text.strip().title()
    if cleaned not in VALID_STATUSES:
        raise ValueError("Status must be Pending, In Progress, or Completed.")
    return cleaned


def get_next_id(tasks):
    """Return the next available integer ID."""
    if not tasks:
        return 1
    return max(item["id"] for item in tasks) + 1


def find_task_by_id(tasks, task_id):
    """Return matching task dictionary by ID, or None if not found."""
    for item in tasks:
        if item["id"] == task_id:
            return item
    return None


def add_task(tasks):
    """Prompt user for task details, validate inputs, and append to tasks list."""
    print("\n--- Add New Task ---")
    try:
        title = input("Task name: ").strip()
        if not title:
            raise ValueError("Task name cannot be empty.")

        description = input("Description (optional): ").strip()
        category = input("Category (Academic, Personal, Project, etc.): ").strip().title()
        if not category:
            raise ValueError("Category cannot be empty.")

        priority = validate_priority(input("Priority (High/Medium/Low): "))
        due_date = validate_date(input("Due date (YYYY-MM-DD): "))

        status_input = input("Status (Pending/In Progress/Completed) [Pending]: ").strip()
        status = validate_status(status_input) if status_input else "Pending"
        completion_date = date.today().isoformat() if status == "Completed" else ""

        new_task = {
            "id": get_next_id(tasks),
            "task": title,
            "description": description,
            "category": category,
            "priority": priority,
            "due_date": due_date,
            "status": status,
            "completion_date": completion_date,
        }
        tasks.append(new_task)
        print(f"Task #{new_task['id']} added successfully.")
        return True
    except ValueError as error:
        print(f"Input error: {error}")
        return False


def display_tasks(tasks):
    """Display all tasks in a clean formatted table."""
    if not tasks:
        print("\nNo tasks found.")
        return

    print("\n" + "-" * 96)
    print(f"{'ID':<4} {'Task':<28} {'Category':<12} {'Priority':<9} {'Due Date':<12} {'Status':<13} {'Completed'}")
    print("-" * 96)
    for item in tasks:
        name = item["task"][:25] + "..." if len(item["task"]) > 28 else item["task"]
        completed_on = item["completion_date"] or "-"
        print(
            f"{item['id']:<4} {name:<28} {item['category']:<12} "
            f"{item['priority']:<9} {item['due_date']:<12} {item['status']:<13} {completed_on}"
        )
    print("-" * 96)


def search_tasks(tasks):
    """Search tasks by keyword across task name, description, and category."""
    keyword = input("\nEnter keyword to search: ").strip().lower()
    if not keyword:
        print("Input error: Search keyword cannot be empty.")
        return

    matches = []
    for item in tasks:
        if (
            keyword in item["task"].lower()
            or keyword in item["description"].lower()
            or keyword in item["category"].lower()
        ):
            matches.append(item)

    print(f"\nSearch results for '{keyword}':")
    display_tasks(matches)


def update_task(tasks):
    """Update an existing task's details or status by ID."""
    print("\n--- Update Task ---")
    try:
        task_id = int(input("Enter Task ID to update: ").strip())
    except ValueError:
        print("Input error: Task ID must be a number.")
        return False

    item = find_task_by_id(tasks, task_id)
    if item is None:
        print(f"Task #{task_id} not found.")
        return False

    print(f"Editing '{item['task']}' (press Enter to keep current value):")
    try:
        new_title = input(f"Task name [{item['task']}]: ").strip()
        new_desc = input(f"Description [{item['description']}]: ").strip()
        new_cat = input(f"Category [{item['category']}]: ").strip()
        new_prio = input(f"Priority [{item['priority']}]: ").strip()
        new_due = input(f"Due date [{item['due_date']}]: ").strip()
        new_status = input(f"Status [{item['status']}]: ").strip()

        updated_priority = validate_priority(new_prio) if new_prio else item["priority"]
        updated_due = validate_date(new_due) if new_due else item["due_date"]
        updated_status = validate_status(new_status) if new_status else item["status"]

        item["task"] = new_title if new_title else item["task"]
        item["description"] = new_desc if new_desc else item["description"]
        item["category"] = new_cat.title() if new_cat else item["category"]
        item["priority"] = updated_priority
        item["due_date"] = updated_due
        item["status"] = updated_status

        if updated_status == "Completed":
            if not item["completion_date"]:
                item["completion_date"] = date.today().isoformat()
        else:
            item["completion_date"] = ""

        print(f"Task #{task_id} updated successfully.")
        return True
    except ValueError as error:
        print(f"Input error: {error}")
        return False


def delete_task(tasks):
    """Delete a task by ID after user confirmation."""
    print("\n--- Delete Task ---")
    try:
        task_id = int(input("Enter Task ID to delete: ").strip())
    except ValueError:
        print("Input error: Task ID must be a number.")
        return False

    item = find_task_by_id(tasks, task_id)
    if item is None:
        print(f"Task #{task_id} not found.")
        return False

    confirm = input(f"Delete '{item['task']}'? (y/n): ").strip().lower()
    if confirm == "y":
        tasks.remove(item)
        print(f"Task #{task_id} deleted.")
        return True

    print("Delete cancelled.")
    return False
