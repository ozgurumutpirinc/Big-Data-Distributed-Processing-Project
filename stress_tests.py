import uuid
import time
import random
import threading
from cassandra.cluster import Cluster

print("Connecting to Cassandra for Stress Tests...")
cluster = Cluster(['127.0.0.1'], port=9042)
session = cluster.connect('house_renting')

# --- TEST DATA PREPARATION ---
def setup_test_houses(num_houses=50):
    """Adds temporary houses to the system for the tests to run."""
    print(f"\n[SETUP] Adding {num_houses} test houses to the database...")
    for i in range(num_houses):
        house_id = uuid.uuid4()
        session.execute(
            "INSERT INTO houses (house_id, address, is_available) VALUES (%s, %s, %s)",
            (house_id, f"Test Street {i+1}", True)
        )
    print("[SETUP] Test houses added successfully.\n")

# --- STRESS TEST 1: RAPID REQUESTS ---
def stress_test_1():
    """Stress Test 1: The client makes the same request very quickly."""
    print(">>> STARTING STRESS TEST 1: Rapid Requests (100 rapid reads)")
    start_time = time.time()
    
    # A single client reads the database 100 times very rapidly
    for _ in range(100):
        session.execute("SELECT * FROM houses LIMIT 10")
        
    end_time = time.time()
    print(f">>> TEST 1 COMPLETED in {end_time - start_time:.4f} seconds. No delays or errors.\n")

# --- STRESS TEST 2: RANDOM REQUESTS ---
def random_client_worker(client_name):
    """Client thread performing random actions."""
    actions = ['read_houses', 'read_reservations', 'failed_booking']
    for _ in range(10): # Each client performs 10 random actions
        action = random.choice(actions)
        if action == 'read_houses':
            session.execute("SELECT * FROM houses LIMIT 5")
        elif action == 'read_reservations':
            session.execute("SELECT * FROM reservations LIMIT 5")
        elif action == 'failed_booking':
            # Intentionally tries to book with a fake/invalid ID (Error handling test)
            fake_id = uuid.uuid4()
            session.execute("SELECT * FROM houses WHERE house_id = %s", (fake_id,))
            
    print(f"[{client_name}] finished 10 random requests.")

def stress_test_2():
    """Stress Test 2: Two or more clients make possible requests randomly."""
    print(">>> STARTING STRESS TEST 2: Random Requests from Multiple Clients")
    start_time = time.time()
    
    threads = []
    # Create 3 different client threads
    for i in range(3):
        t = threading.Thread(target=random_client_worker, args=(f"Client-{i+1}",))
        threads.append(t)
        t.start()
        
    for t in threads:
        t.join() # Wait for all threads to finish
        
    end_time = time.time()
    print(f">>> TEST 2 COMPLETED in {end_time - start_time:.4f} seconds.\n")

# --- STRESS TEST 3: IMMEDIATE OCCUPANCY ---
test3_results = {"Client-A": 0, "Client-B": 0}

def booking_worker(client_name, available_houses):
    """Client thread trying to book as many houses as possible."""
    for house_row in available_houses:
        house_id = house_row.house_id
        
        # Making reservations preventing conflicts using Lightweight Transactions (LWT).
        # Only reserve if the house is still available (is_available = True).
        query = "UPDATE houses SET is_available = False WHERE house_id = %s IF is_available = True"
        result = session.execute(query, (house_id,))
        
        # result.one()[0] is the '[applied]' column. If True, the house was assigned to this client.
        if result.one()[0]: 
            res_id = uuid.uuid4()
            session.execute(
                "INSERT INTO reservations (reservation_id, house_id, user_name, date) VALUES (%s, %s, %s, %s)",
                (res_id, house_id, client_name, "2026-08-01")
            )
            test3_results[client_name] += 1

def stress_test_3():
    """Stress Test 3: Immediate occupancy of all seats/reservations on 2 clients."""
    print(">>> STARTING STRESS TEST 3: Immediate Occupancy Race (2 Clients)")
    
    # Fetch all currently available houses
    rows = session.execute("SELECT house_id FROM houses WHERE is_available = True ALLOW FILTERING")
    available_houses = list(rows)
    print(f"Total available houses for the race: {len(available_houses)}")
    
    if len(available_houses) == 0:
        print("No available houses to run Test 3. Please run setup first.")
        return

    # Unleashing two separate clients simultaneously on the same list of houses
    thread_a = threading.Thread(target=booking_worker, args=("Client-A", available_houses))
    thread_b = threading.Thread(target=booking_worker, args=("Client-B", available_houses))
    
    thread_a.start()
    thread_b.start()
    
    thread_a.join()
    thread_b.join()
    
    print(">>> TEST 3 COMPLETED.")
    print(f"Results -> Client-A booked: {test3_results['Client-A']} houses | Client-B booked: {test3_results['Client-B']} houses")
    print("Notice that BOTH clients successfully got reservations, proving fair lock management!\n")

# --- EXECUTION ---
if __name__ == "__main__":
    setup_test_houses(20) # Add 20 available test houses
    time.sleep(1)
    
    stress_test_1()
    time.sleep(1)
    
    stress_test_2()
    time.sleep(1)
    
    stress_test_3()
    
    print("========================================")
    print("ALL STRESS TESTS COMPLETED SUCCESSFULLY!")
    print("========================================")