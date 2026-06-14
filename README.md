# Distributed House Renting System

## Description
This is a console-based application that uses a distributed Apache Cassandra database to manage a house renting system. It fulfills the "Distributed Database Application" theme requirements, featuring a multi-node cluster, full CRUD operations for reservations, and rigorous stress testing to handle concurrent large-scale data loads.

## Prerequisites
* Docker Desktop (for running the Cassandra cluster)
* Python 3.11 
* `cassandra-driver` Python package

## How to Run the Project

1. **Start the Database Cluster:** Open your terminal in the project directory and run:
   `docker-compose up -d`
   *CRITICAL: Wait exactly 2 minutes for the Cassandra nodes to fully initialize and join the cluster before proceeding.*

2. **Verify Cluster Status:**
   Ensure both nodes are fully operational by checking their status:
   `docker exec -it cassandra-node1 nodetool status`
   *(You should see `UN` - Up Normal - next to the node addresses).*

3. **Run the Main Application:** To access the main console menu and perform CRUD operations, run:
   `python app.py`
   *(This script will automatically seed the database with 5 initial houses).*

4. **Run Stress Tests:** To verify system stability under heavy load, concurrency, and immediate occupancy scenarios, open a new terminal and run:
   `python stress_tests.py`
   *(This script runs independently and adds temporary test data to simulate multiple clients competing for reservations).*