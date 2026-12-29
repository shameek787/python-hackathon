# WaterWatch - Water Consumption & Resource Monitoring System

import csv
import json
import os



consumers = []   # list of dictionaries, one dictionary per consumer
records = []     # list of dictionaries, one dictionary per monthly record

RATES = {"Residential": 5, "Commercial": 10}      # rupees per unit
LIMITS = {"Residential": 100, "Commercial": 500}  # max units per month




def find_consumer(cid):
    for c in consumers:
        if c["id"] == cid:
            return c
    return None


def find_record(rid):
    for r in records:
        if r["record_id"] == rid:
            return r
    return None


def input_type():
    while True:
        choice = input("Type (R = Residential, C = Commercial): ").strip().upper()
        if choice == "R":
            return "Residential"
        if choice == "C":
            return "Commercial"
        print("Please enter R or C.")


def input_units():
    while True:
        try:
            units = float(input("Water units used: "))
            if units >= 0:
                return units
            print("Units cannot be negative.")
        except ValueError:
            print("Please enter a number.")


def input_month():
    while True:
        month = input("Month (YYYY-MM, example 2026-12): ").strip()
        parts = month.split("-")
        if len(month) == 7 and len(parts) == 2:
            if parts[0].isdigit() and parts[1].isdigit():
                if 1 <= int(parts[1]) <= 12:
                    return month
        print("Wrong format. Example: 2026-12")


# PART A - CONSUMER MANAGEMENT (Rafiq)

def show_consumer(c):
    print(c["id"], "|", c["name"], "|", c["address"], "|", c["type"])


def register_consumer():
    cid = input("Consumer ID: ").strip()
    if cid == "":
        print("ID cannot be empty.")
        return
    if find_consumer(cid) is not None:
        print("This ID already exists.")
        return
    name = input("Name: ").strip()
    address = input("Address: ").strip()
    ctype = input_type()
    consumers.append({"id": cid, "name": name, "address": address, "type": ctype})
    print("Consumer registered.")


def display_consumers():
    if len(consumers) == 0:
        print("No consumers found.")
    for c in consumers:
        show_consumer(c)


def search_consumer():
    text = input("Enter ID or name: ").strip().lower()
    found = False
    for c in consumers:
        if text == c["id"].lower() or text in c["name"].lower():
            show_consumer(c)
            found = True
    if not found:
        print("No match found.")


def update_consumer():
    c = find_consumer(input("Consumer ID to update: ").strip())
    if c is None:
        print("Consumer not found.")
        return
    c["name"] = input("New name: ").strip()
    c["address"] = input("New address: ").strip()
    c["type"] = input_type()
    print("Consumer updated.")


def delete_consumer():
    c = find_consumer(input("Consumer ID to delete: ").strip())
    if c is None:
        print("Consumer not found.")
        return
    consumers.remove(c)
    
    for r in records.copy():
        if r["consumer_id"] == c["id"]:
            records.remove(r)
    print("Consumer and their records deleted.")


def display_by_type():
    for ctype in ["Residential", "Commercial"]:
        print(ctype + ":")
        for c in consumers:
            if c["type"] == ctype:
                show_consumer(c)


# PART B - WATER USAGE MANAGEMENT (Sharan)

def calculate_bill(cid, units):
    c = find_consumer(cid)
    return units * RATES[c["type"]]


def show_record(r):
    print(r["record_id"], "|", r["consumer_id"], "|", r["month"], "|",
          r["units"], "units | Rs.", r["bill"], "| Paid:", r["paid"])


def add_record():
    rid = input("Record ID: ").strip()
    if rid == "" or find_record(rid) is not None:
        print("Record ID is empty or already exists.")
        return
    cid = input("Consumer ID: ").strip()
    if find_consumer(cid) is None:
        print("Consumer not found. Register the consumer first.")
        return
    month = input_month()
    for r in records:
        if r["consumer_id"] == cid and r["month"] == month:
            print("This consumer already has a record for this month.")
            return
    units = input_units()
    bill = calculate_bill(cid, units)
    records.append({"record_id": rid, "consumer_id": cid, "month": month,
                    "units": units, "bill": bill, "paid": "No"})
    print("Record added. Bill = Rs.", bill)


def show_bills():
    if len(records) == 0:
        print("No records found.")
    for r in records:
        show_record(r)


def update_record():
    r = find_record(input("Record ID to update: ").strip())
    if r is None:
        print("Record not found.")
        return
    r["units"] = input_units()
    r["bill"] = calculate_bill(r["consumer_id"], r["units"])
    if input("Is the bill paid? (y/n): ").strip().lower() == "y":
        r["paid"] = "Yes"
    else:
        r["paid"] = "No"
    print("Record updated. Bill = Rs.", r["bill"])


def show_over_limit():
    found = False
    for r in records:
        c = find_consumer(r["consumer_id"])
        limit = LIMITS[c["type"]]
        if r["units"] > limit:
            print(c["name"], "used", r["units"], "units in", r["month"],
                  "(limit is", limit, ")")
            found = True
    if not found:
        print("Nobody crossed the limit.")


def show_history():
    cid = input("Consumer ID: ").strip()
    history = []
    for r in records:
        if r["consumer_id"] == cid:
            history.append(r)
    if len(history) == 0:
        print("No history found.")
    history.sort(key=lambda r: r["month"])
    for r in history:
        show_record(r)


def show_pending():
    total = 0
    for r in records:
        if r["paid"] == "No":
            show_record(r)
            total = total + r["bill"]
    print("Total pending amount = Rs.", total)


# PART C - WATER ANALYTICS (Shameek)

def units_per_consumer():
    totals = {}
    for r in records:
        cid = r["consumer_id"]
        totals[cid] = totals.get(cid, 0) + r["units"]
    return totals


def total_consumption():
    total = 0
    for r in records:
        total = total + r["units"]
    return total


def show_top3():
    totals = units_per_consumer()
    ids = sorted(totals, key=lambda cid: totals[cid], reverse=True)
    for cid in ids[:3]:
        print(find_consumer(cid)["name"], "-", totals[cid], "units")


def show_total():
    print("Total water consumption =", total_consumption(), "units")


def show_max_month():
    if len(records) == 0:
        print("No records found.")
        return
    months = {}
    for r in records:
        months[r["month"]] = months.get(r["month"], 0) + r["units"]
    best = max(months, key=lambda m: months[m])
    print("Highest month:", best, "with", months[best], "units")


def show_average():
    if len(consumers) == 0:
        print("No consumers found.")
        return
    average = total_consumption() / len(consumers)
    print("Average per consumer =", round(average, 2), "units")


def show_unusual():
    found = False
    for c in consumers:
        history = []
        for r in records:
            if r["consumer_id"] == c["id"]:
                history.append(r)
        history.sort(key=lambda r: r["month"])
        for i in range(1, len(history)):
            old = history[i - 1]["units"]
            new = history[i]["units"]
            if new > old * 1.5:
                print(c["name"], "went from", old, "to", new,
                      "units in", history[i]["month"])
                found = True
    if not found:
        print("No unusual increase found.")


def show_revenue():
    total = 0
    for r in records:
        total = total + r["bill"]
    print("Total billing revenue = Rs.", total)


# PART D - REPORTS AND DATA MANAGEMENT (Shivakumar)

def save_consumers():
    with open("consumers.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["id", "name", "address", "type"])
        writer.writeheader()
        writer.writerows(consumers)
    print("Saved consumers.csv")


def save_records():
    with open("records.json", "w") as f:
        json.dump(records, f, indent=4)
    print("Saved records.json")


def save_billing():
    with open("billing.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["month", "consumer_id", "bill", "paid"])
        for r in sorted(records, key=lambda r: r["month"]):
            writer.writerow([r["month"], r["consumer_id"], r["bill"], r["paid"]])
    print("Saved billing.csv")


def load_data():
    if os.path.exists("consumers.csv"):
        consumers.clear()
        with open("consumers.csv", newline="") as f:
            for row in csv.DictReader(f):
                consumers.append(row)
    if os.path.exists("records.json"):
        records.clear()
        with open("records.json") as f:
            records.extend(json.load(f))
    print("Loaded", len(consumers), "consumers and", len(records), "records.")


def monthly_report():
    month = input_month()
    total_units = 0
    total_bill = 0
    lines = ["WATERWATCH REPORT FOR " + month]
    for r in records:
        if r["month"] == month:
            name = find_consumer(r["consumer_id"])["name"]
            lines.append(f"{name}: {r['units']} units, Rs. {r['bill']}, Paid: {r['paid']}")
            total_units = total_units + r["units"]
            total_bill = total_bill + r["bill"]
    lines.append(f"Total units: {total_units}")
    lines.append(f"Total billing: Rs. {total_bill}")
    text = "\n".join(lines)
    print(text)
    with open("report_" + month + ".txt", "w") as f:
        f.write(text)
    print("Saved report_" + month + ".txt")




def run_menu(title, options):
    
    while True:
        print("\n" + title)
        for i in range(len(options)):
            print(i + 1, "-", options[i][0])
        print("0 - Back / Exit")
        choice = input("Choose: ").strip()
        if choice == "0":
            return
        if choice.isdigit() and int(choice) <= len(options):
            print()
            options[int(choice) - 1][1]()   
        else:
            print("Invalid choice.")


def menu_a():
    run_menu("CONSUMER MANAGEMENT", [
        ("Register consumer", register_consumer),
        ("Display all consumers", display_consumers),
        ("Search consumer", search_consumer),
        ("Update consumer", update_consumer),
        ("Delete consumer", delete_consumer),
        ("Show residential and commercial separately", display_by_type)])


def menu_b():
    run_menu("WATER USAGE", [
        ("Add consumption record", add_record),
        ("Show all bills", show_bills),
        ("Update record / mark bill as paid", update_record),
        ("Consumers over the limit", show_over_limit),
        ("Monthly history of a consumer", show_history),
        ("Pending bills", show_pending)])


def menu_c():
    run_menu("WATER ANALYTICS", [
        ("Top 3 consumers", show_top3),
        ("Total consumption", show_total),
        ("Month with maximum consumption", show_max_month),
        ("Average per consumer", show_average),
        ("Unusual usage increases", show_unusual),
        ("Total billing revenue", show_revenue)])


def menu_d():
    run_menu("REPORTS AND DATA", [
        ("Save consumers to CSV", save_consumers),
        ("Save records to JSON", save_records),
        ("Save monthly billing records", save_billing),
        ("Load previous records", load_data),
        ("Generate monthly report", monthly_report)])




load_data()
run_menu("WATERWATCH", [
    ("Consumer Management", menu_a),
    ("Water Usage", menu_b),
    ("Water Analytics", menu_c),
    ("Reports and Data", menu_d)])
save_consumers()
save_records()
save_billing()
print("Goodbye!")
