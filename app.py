from cassandra.cluster import Cluster

# Connecting to node1
cluster = Cluster(['127.0.0.1'], port=9042)
session = cluster.connect()

# Creating a database with replication factor of 3 since there are 3 nodes in the cluster
session.execute("""
    CREATE KEYSPACE IF NOT EXISTS house_renting 
    WITH replication = {'class': 'SimpleStrategy', 'replication_factor': '3'}
""")
session.set_keyspace('house_renting')

# Table for houses and reservations
session.execute("""
    CREATE TABLE IF NOT EXISTS houses (
        house_id UUID PRIMARY KEY,
        address TEXT,
        is_available BOOLEAN
    )
""")

session.execute("""
    CREATE TABLE IF NOT EXISTS reservations (
        reservation_id UUID PRIMARY KEY,
        house_id UUID,
        user_name TEXT,
        date TEXT
    )
""")
print("Database and tables are ready")


import uuid
from datetime import datetime
from cassandra.cluster import Cluster

# Connect to the Cassandra cluster (Node 1 on localhost)
print("Connecting to Cassandra cluster...")
cluster = Cluster(['127.0.0.1'], port=9042)
session = cluster.connect()

# Create Keyspace with SimpleStrategy and replication factor of 3 for the cluster
session.execute("""
    CREATE KEYSPACE IF NOT EXISTS house_renting 
    WITH replication = {'class': 'SimpleStrategy', 'replication_factor': '3'}
""")
session.set_keyspace('house_renting')

# Create the 'houses' table
session.execute("""
    CREATE TABLE IF NOT EXISTS houses (
        house_id UUID PRIMARY KEY,
        address TEXT,
        is_available BOOLEAN
    )
""")

# Create the 'reservations' table
session.execute("""
    CREATE TABLE IF NOT EXISTS reservations (
        reservation_id UUID PRIMARY KEY,
        house_id UUID,
        user_name TEXT,
        date TEXT
    )
""")
print("Database and tables are ready!\n")

# Add a sample house to the system for testing purposes
sample_house_id = uuid.uuid4()
session.execute(
    "INSERT INTO houses (house_id, address, is_available) VALUES (%s, %s, %s) IF NOT EXISTS",
    (sample_house_id, "Poznan City Center - 2 Bedroom Apartment", True)
)

# --- CORE FUNCTIONALITIES (CRUD) ---

def make_reservation():
    """Creates a new reservation and saves it to the database."""
    print("\n--- MAKE A RESERVATION ---")
    user_name = input("Full Name: ")
    date = input("Reservation Date (e.g., 2026-06-15): ")
    
    # 1. Find the first available house
    rows = session.execute("SELECT house_id, address FROM houses WHERE is_available = True ALLOW FILTERING")
    available_house = rows.one()
    
    if not available_house:
        print("Sorry, there are currently no available houses.")
        return

    # 2. Reserve the house
    reservation_id = uuid.uuid4()
    
    # Insert the reservation record [cite: 19]
    session.execute(
        "INSERT INTO reservations (reservation_id, house_id, user_name, date) VALUES (%s, %s, %s, %s)",
        (reservation_id, available_house.house_id, user_name, date)
    )
    
    # Update the house status to unavailable
    session.execute(
        "UPDATE houses SET is_available = False WHERE house_id = %s",
        (available_house.house_id,)
    )
    
    print(f"Success! The house at '{available_house.address}' has been reserved for you.")
    print(f"Reservation ID (Keep this for updates): {reservation_id}")


def update_reservation():
    """Updates the date of an existing reservation."""
    print("\n--- UPDATE RESERVATION ---")
    res_id_str = input("Enter your Reservation ID to update: ")
    new_date = input("New Reservation Date (e.g., 2026-07-01): ")
    
    try:
        res_id = uuid.UUID(res_id_str)
        # Find and update the reservation [cite: 19]
        session.execute(
            "UPDATE reservations SET date = %s WHERE reservation_id = %s",
            (new_date, res_id)
        )
        print("Your reservation date has been successfully updated!")
    except ValueError:
        print("Invalid ID format. Please try again.")


def view_reservations():
    """Displays all reservations and the users who made them."""
    print("\n--- CURRENT RESERVATIONS ---")
    # Fetch and display entries [cite: 20]
    rows = session.execute("SELECT reservation_id, user_name, date FROM reservations")
    
    count = 0
    for row in rows:
        print(f"Client: {row.user_name} | Date: {row.date} | Reservation ID: {row.reservation_id}")
        count += 1
        
    if count == 0:
        print("There are no reservations in the system yet.")


# --- CONSOLE MENU ---
def main_menu():
    """Main loop for the console application."""
    while True:
        print("\n" + "="*30)
        print(" HOUSE RENTING SYSTEM ")
        print("="*30)
        print("1. Make Reservation")
        print("2. Update Reservation")
        print("3. View Reservations")
        print("4. Exit")
        
        choice = input("Please select an option (1/2/3/4): ")
        
        if choice == '1':
            make_reservation()
        elif choice == '2':
            update_reservation()
        elif choice == '3':
            view_reservations()
        elif choice == '4':
            print("Exiting the system...")
            break
        else:
            print("Invalid selection. Please try again.")

if __name__ == "__main__":
    main_menu()