# Distributed House Renting System

## Description
This is a console-based application that uses a distributed Apache Cassandra database to manage a house renting system. It fulfills the "Distributed Database Application" theme requirements, featuring a multi-node cluster, full CRUD operations for reservations, and rigorous stress testing to handle concurrent large-scale data loads.

## Prerequisites
* Docker Desktop (for running the Cassandra cluster)
* Python 3.11 
* `cassandra-driver` Python package

## How to Run the Project
1. **Start the Database:** Open your terminal in the project directory and run:
   `docker-compose up -d`
   *(Wait about 1-2 minutes for the nodes to fully initialize).*
2. **Run the Application:** To access the main console menu, run:
   `python app.py`
3. **Run Stress Tests:** To verify system stability under heavy load and concurrency, run:
   `python stress_tests.py`