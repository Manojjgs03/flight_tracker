# Flight Tracker Application
# Author: Jogi Ganesh Satya Manoj

import requests
import sqlite3

conn = sqlite3.connect("flights.db")
cursor = conn.cursor()

cursor.execute("""
    CREATE TABLE IF NOT EXISTS flights (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        airline TEXT,
        flight_number TEXT,
        status TEXT,
        departure TEXT,
        arrival TEXT,
        delay INTEGER
    )
""")
conn.commit()

def fetch_and_save(origin, destination):
    print(f"\nFetching flights from {origin} to {destination}...")
    url = "http://api.aviationstack.com/v1/flights"
    params = {
        "access_key": "260eaa6f3e0d95b36d63c94d68c92676",
        "dep_iata": origin,
        "arr_iata": destination
    }
    response = requests.get(url, params=params)
    data = response.json()
    flights = data["data"]
    cursor.execute("DELETE FROM flights")
    for flight in flights[:10]:
        airline = flight["airline"]["name"]
        flight_number = flight["flight"]["iata"]
        status = flight["flight_status"]
        departure = flight["departure"]["scheduled"]
        arrival = flight["arrival"]["scheduled"]
        delay = flight["departure"]["delay"]
        cursor.execute("""
            INSERT INTO flights (airline, flight_number, status, departure, arrival, delay)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (airline, flight_number, status, departure, arrival, delay))
    conn.commit()
    print("Flights saved successfully!")

def check_alerts():
    print("\nChecking for delays...")
    print("-" * 50)
    cursor.execute("SELECT * FROM flights")
    rows = cursor.fetchall()
    alert_found = False
    for row in rows:
        delay = row[6]
        if delay is not None and delay > 0:
            print(f"⚠️  ALERT: {row[1]} {row[2]} is DELAYED by {delay} minutes!")
            alert_found = True
    if not alert_found:
        print("✅ No delays found! All flights on time.")
    print("-" * 50)

def show_flights():
    print("\nAll Flights:")
    print("-" * 50)
    cursor.execute("SELECT * FROM flights")
    rows = cursor.fetchall()
    for row in rows:
        print(f"✈️  {row[1]} | {row[2]} | Status: {row[3]}")
        print(f"    Departure: {row[4]}")
        print(f"    Arrival:   {row[5]}")
        if row[6]:
            print(f"    Delay: {row[6]} mins")
        print()

print("=" * 50)
print("   FLIGHT TRACKER - by Manoj")
print("=" * 50)

origin = input("\nEnter origin airport code: ")
destination = input("Enter destination airport code: ")

fetch_and_save(origin, destination)
show_flights()
check_alerts()