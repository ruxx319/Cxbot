"""
CXBot Terminal Client
A simple terminal interface for the CXBot API.
"""

import requests

BASE_URL = "http://localhost:8000"


def clear_screen():
    """Print some newlines to simulate clearing."""
    print("\n" * 2)


def print_header(title):
    """Print a formatted header."""
    print("\n" + "=" * 50)
    print("  " + title)
    print("=" * 50)


# ============== ADMIN FUNCTIONS ==============

def admin_login():
    """Handle admin login."""
    print_header("ADMIN LOGIN")
    pin = input("Enter admin PIN: ")
    try:
        response = requests.post(BASE_URL + "/admin/auth", params={"pin": pin})
        if response.status_code == 200:
            print("Login successful!")
            return True
        else:
            print("Invalid PIN. Access denied.")
            return False
    except:
        print("Error: Cannot connect to server.")
        return False


def admin_menu():
    """Show admin menu."""
    while True:
        print_header("ADMIN MENU")
        print("1. Manage Bots")
        print("2. Manage Knowledge Base")
        print("3. Logout")
        choice = input("\nEnter choice (1-3): ")

        if choice == "1":
            manage_bots()
        elif choice == "2":
            manage_kb()
        elif choice == "3":
            print("Logged out.")
            break
        else:
            print("Invalid choice.")


def manage_bots():
    """Manage bots menu."""
    while True:
        print_header("MANAGE BOTS")
        print("1. List all bots")
        print("2. Create new bot")
        print("3. Update bot")
        print("4. Delete bot")
        print("5. Back")
        choice = input("\nEnter choice (1-5): ")

        if choice == "1":
            list_bots()
        elif choice == "2":
            create_bot()
        elif choice == "3":
            update_bot()
        elif choice == "4":
            delete_bot()
        elif choice == "5":
            break
        else:
            print("Invalid choice.")


def list_bots():
    """List all bots."""
    try:
        response = requests.get(BASE_URL + "/admin/bots")
        data = response.json()
        bots = data.get("bots", [])
        print_header("ALL BOTS")
        if len(bots) == 0:
            print("No bots found.")
        else:
            for bot in bots:
                print("ID: " + bot["id"])
                print("Name: " + bot["name"])
                print("Description: " + bot["description"])
                print("-" * 30)
    except:
        print("Error: Cannot connect to server.")


def create_bot():
    """Create a new bot."""
    print_header("CREATE BOT")
    name = input("Enter bot name: ")
    description = input("Enter bot description: ")
    try:
        response = requests.post(BASE_URL + "/admin/bots", params={
            "name": name,
            "description": description
        })
        data = response.json()
        if data.get("success"):
            print("Bot created successfully!")
            print("Bot ID: " + data["bot"]["id"])
        else:
            print("Error creating bot.")
    except:
        print("Error: Cannot connect to server.")


def update_bot():
    """Update a bot."""
    list_bots()
    print_header("UPDATE BOT")
    bot_id = input("Enter bot ID to update: ")
    name = input("Enter new name (leave empty to skip): ")
    description = input("Enter new description (leave empty to skip): ")

    params = {}
    if name:
        params["name"] = name
    if description:
        params["description"] = description

    if not params:
        print("Nothing to update.")
        return

    try:
        response = requests.put(BASE_URL + "/admin/bots/" + bot_id, params=params)
        if response.status_code == 200:
            print("Bot updated successfully!")
        elif response.status_code == 404:
            print("Bot not found.")
        else:
            print("Error updating bot.")
    except:
        print("Error: Cannot connect to server.")


def delete_bot():
    """Delete a bot."""
    list_bots()
    print_header("DELETE BOT")
    bot_id = input("Enter bot ID to delete: ")
    confirm = input("Are you sure? (y/n): ")
    if confirm.lower() != "y":
        print("Cancelled.")
        return
    try:
        response = requests.delete(BASE_URL + "/admin/bots/" + bot_id)
        if response.status_code == 200:
            print("Bot deleted successfully!")
        elif response.status_code == 404:
            print("Bot not found.")
        else:
            print("Error deleting bot.")
    except:
        print("Error: Cannot connect to server.")


def manage_kb():
    """Manage knowledge base menu."""
    list_bots()
    bot_id = input("\nEnter bot ID to manage KB: ")

    while True:
        print_header("MANAGE KB - Bot: " + bot_id)
        print("1. List all KB entries")
        print("2. Add KB entry")
        print("3. Update KB entry")
        print("4. Delete KB entry")
        print("5. Back")
        choice = input("\nEnter choice (1-5): ")

        if choice == "1":
            list_kb(bot_id)
        elif choice == "2":
            create_kb(bot_id)
        elif choice == "3":
            update_kb(bot_id)
        elif choice == "4":
            delete_kb(bot_id)
        elif choice == "5":
            break
        else:
            print("Invalid choice.")


def list_kb(bot_id):
    """List all KB entries for a bot."""
    try:
        response = requests.get(BASE_URL + "/admin/bots/" + bot_id + "/kb")
        data = response.json()
        entries = data.get("entries", [])
        print_header("KB ENTRIES")
        if len(entries) == 0:
            print("No KB entries found.")
        else:
            for entry in entries:
                print("ID: " + entry["id"])
                print("Q: " + entry["question"])
                print("A: " + entry["answer"])
                print("-" * 30)
    except:
        print("Error: Cannot connect to server.")


def create_kb(bot_id):
    """Add a KB entry."""
    print_header("ADD KB ENTRY")
    question = input("Enter question: ")
    answer = input("Enter answer: ")
    try:
        response = requests.post(BASE_URL + "/admin/bots/" + bot_id + "/kb", params={
            "question": question,
            "answer": answer
        })
        data = response.json()
        if data.get("success"):
            print("KB entry added successfully!")
            print("Entry ID: " + data["entry"]["id"])
        else:
            print("Error adding KB entry.")
    except:
        print("Error: Cannot connect to server.")


def update_kb(bot_id):
    """Update a KB entry."""
    list_kb(bot_id)
    print_header("UPDATE KB ENTRY")
    entry_id = input("Enter entry ID to update: ")
    question = input("Enter new question (leave empty to skip): ")
    answer = input("Enter new answer (leave empty to skip): ")

    params = {}
    if question:
        params["question"] = question
    if answer:
        params["answer"] = answer

    if not params:
        print("Nothing to update.")
        return

    try:
        response = requests.put(BASE_URL + "/admin/bots/" + bot_id + "/kb/" + entry_id, params=params)
        if response.status_code == 200:
            print("KB entry updated successfully!")
        elif response.status_code == 404:
            print("KB entry not found.")
        else:
            print("Error updating KB entry.")
    except:
        print("Error: Cannot connect to server.")


def delete_kb(bot_id):
    """Delete a KB entry."""
    list_kb(bot_id)
    print_header("DELETE KB ENTRY")
    entry_id = input("Enter entry ID to delete: ")
    confirm = input("Are you sure? (y/n): ")
    if confirm.lower() != "y":
        print("Cancelled.")
        return
    try:
        response = requests.delete(BASE_URL + "/admin/bots/" + bot_id + "/kb/" + entry_id)
        if response.status_code == 200:
            print("KB entry deleted successfully!")
        elif response.status_code == 404:
            print("KB entry not found.")
        else:
            print("Error deleting KB entry.")
    except:
        print("Error: Cannot connect to server.")


# ============== CUSTOMER FUNCTIONS ==============

def customer_menu():
    """Customer chat interface."""
    # First show available bots
    try:
        response = requests.get(BASE_URL + "/admin/bots")
        data = response.json()
        bots = data.get("bots", [])

        print_header("AVAILABLE BOTS")
        if len(bots) == 0:
            print("No bots available. Please ask admin to create one.")
            return

        for i in range(len(bots)):
            print(str(i + 1) + ". " + bots[i]["name"] + " - " + bots[i]["description"])

        choice = input("\nSelect bot number: ")
        try:
            index = int(choice) - 1
            if index < 0 or index >= len(bots):
                print("Invalid selection.")
                return
            bot_id = bots[index]["id"]
            bot_name = bots[index]["name"]
        except:
            print("Invalid selection.")
            return

        # Start chat
        chat_with_bot(bot_id, bot_name)

    except:
        print("Error: Cannot connect to server.")


def chat_with_bot(bot_id, bot_name):
    """Chat with a specific bot."""
    session_id = None

    print_header("CHAT WITH " + bot_name.upper())
    print("Type 'quit' to exit chat.\n")

    while True:
        message = input("You: ")
        if message.lower() == "quit":
            print("Goodbye!")
            break

        if not message.strip():
            continue

        try:
            params = {"message": message}
            if session_id:
                params["session_id"] = session_id

            response = requests.post(BASE_URL + "/chat/" + bot_id, params=params)
            data = response.json()

            if "error" in data:
                print("Error: " + str(data["error"]))
            else:
                session_id = data.get("session_id")
                bot_response = data.get("response", "No response")
                print("\n" + bot_name + ": " + bot_response + "\n")
        except Exception as e:
            print("Error: Cannot connect to server. " + str(e))


# ============== MAIN ==============

def main():
    """Main function."""
    print_header("WELCOME TO CXBOT")
    print("Customer Support Bot System")

    while True:
        print("\n1. Admin Login")
        print("2. Customer Chat")
        print("3. Exit")
        choice = input("\nEnter choice (1-3): ")

        if choice == "1":
            if admin_login():
                admin_menu()
        elif choice == "2":
            customer_menu()
        elif choice == "3":
            print("Goodbye!")
            break
        else:
            print("Invalid choice.")


if __name__ == "__main__":
    main()
