"""A simple command-line TODO list manager."""

import json
import os
import sys

TODO_FILE = "todos.json"


def load_todos():
    """Load todos from the JSON file."""
    if not os.path.exists(TODO_FILE):
        return []
    with open(TODO_FILE, "r") as f:
        return json.load(f)


def save_todos(todos):
    """Save todos to the JSON file."""
    with open(TODO_FILE, "w") as f:
        json.dump(todos, f, indent=2)


def add_todo(description):
    """Add a new todo item."""
    todos = load_todos()
    todo = {"id": len(todos) + 1, "description": description, "done": False}
    todos.append(todo)
    save_todos(todos)
    print(f"Added: {description}")


def list_todos():
    """List all todo items."""
    todos = load_todos()
    if not todos:
        print("No todos yet. Add one with: python todo.py add <description>")
        return
    for todo in todos:
        status = "✓" if todo["done"] else "○"
        print(f"  {status} [{todo['id']}] {todo['description']}")


def complete_todo(todo_id):
    """Mark a todo item as complete."""
    todos = load_todos()
    for todo in todos:
        if todo["id"] == todo_id:
            todo["done"] = True
            save_todos(todos)
            print(f"Completed: {todo['description']}")
            return
    print(f"Todo #{todo_id} not found.")


def delete_todo(todo_id):
    """Delete a todo item."""
    todos = load_todos()
    updated = [t for t in todos if t["id"] != todo_id]
    if len(updated) == len(todos):
        print(f"Todo #{todo_id} not found.")
        return
    save_todos(updated)
    print(f"Deleted todo #{todo_id}.")


def main():
    """Parse arguments and run the appropriate command."""
    if len(sys.argv) < 2:
        print("Usage: python todo.py <command> [args]")
        print("Commands: add, list, done, delete")
        sys.exit(1)

    command = sys.argv[1]

    if command == "add":
        if len(sys.argv) < 3:
            print("Usage: python todo.py add <description>")
            sys.exit(1)
        add_todo(" ".join(sys.argv[2:]))
    elif command == "list":
        list_todos()
    elif command == "done":
        if len(sys.argv) < 3:
            print("Usage: python todo.py done <id>")
            sys.exit(1)
        complete_todo(int(sys.argv[2]))
    elif command == "delete":
        if len(sys.argv) < 3:
            print("Usage: python todo.py delete <id>")
            sys.exit(1)
        delete_todo(int(sys.argv[2]))
    else:
        print(f"Unknown command: {command}")
        sys.exit(1)


if __name__ == "__main__":
    main()
