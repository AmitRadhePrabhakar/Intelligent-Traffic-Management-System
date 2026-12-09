"""Intelligent Traffic and Public Transportation Management System - CLI entry point.
Usage:  python main.py            (interactive menu)
        python main.py --demo     (runs everything with sample data)"""
import sys
from pathlib import Path
import pandas as pd

import analytics as an
from models import Stop, Route, Bus, Passenger
from structures import TransportGraph, PassengerQueue, ScheduleManager
from validators import validate, validate_passenger
from reports import generate_reports
import scraper

DATA_FILE = Path("data/traffic_data.csv")


def build_system():
    """Create stops, routes, buses, graph, schedules and queues."""
    names = ["Majestic", "MG Road", "Indiranagar", "Whitefield", "Electronic City",
             "Hebbal", "Koramangala", "Jayanagar", "Yeshwanthpur", "Silk Board"]
    stops = {f"S{i+1:03d}": Stop(f"S{i+1:03d}", n) for i, n in enumerate(names)}
    routes = {c: Route(c, f"Route {c}", s) for c, s in an.ROUTES.items()}
    buses = [Bus(reg_no="KA 01 AB 1234", bus_id="B001", route_code="500C"),
             Bus(reg_no="KA-05-F-4521", bus_id="B002", route_code="G4"),
             Bus(reg_no="KA51AC9087", bus_id="B003", route_code="R101")]
    graph = TransportGraph()
    for r in routes.values():
        graph.build_from_route(r.stops, minutes_between=6)
    sched = ScheduleManager()
    for b, t in zip(buses, ["07:30", "07:15", "07:45"]):
        sched.add(t, b.route_code, b.bus_id)
    queues = {sid: PassengerQueue(sid) for sid in stops}
    return stops, routes, buses, graph, sched, queues


def demo():
    stops, routes, buses, graph, sched, queues = build_system()
    print("== Buses ==")
    for b in buses:
        print(f"  {b.bus_id} {b.reg_no} on {b.route_code}")

    print("\n== Schedule (next departures) ==")
    for t, r, b in sched.upcoming(3):
        print(f"  {t}  route {r}  bus {b}")

    print("\n== Route planning ==")
    path, mins = graph.fastest("S001", "S010")
    print("  Fastest S001->S010:", " -> ".join(stops[s].name for s in path), f"({mins} min)")
    print("  Fewest stops S006->S005:", graph.fewest_stops("S006", "S005"))

    print("\n== Passenger queue at Majestic ==")
    for pid in ["P1001", "P1002", "P1003", "P1004"]:
        queues["S001"].join(pid)
    print("  Waiting:", len(queues["S001"]), "| Boarded:", queues["S001"].board(3))

    print("\n== Regex validation ==")
    for reg in ["KA01AB1234", "KA 05 F 4521", "K01AB12", "MH12DE123"]:
        print(f"  vehicle {reg!r}: {validate('vehicle_reg', reg)}")
    for rc in ["500C", "G-4", "R101", "99999", "x"]:
        print(f"  route {rc!r}: {validate('route_code', rc)}")
    good = {"passenger_id": "P1001", "name": "Amit Prabhakar",
            "phone": "+91 84315 09935".replace(" ", ""), "email": "amit@example.com"}
    bad = {"passenger_id": "1", "name": "7", "phone": "12345", "email": "nope"}
    print("  passenger good ->", validate_passenger(good) or "valid")
    print("  passenger bad  ->", validate_passenger(bad))

    print("\n== Data + analysis ==")
    DATA_FILE.parent.mkdir(exist_ok=True)
    if not DATA_FILE.exists():
        an.generate_sample_data().to_csv(DATA_FILE, index=False)
    df = an.load_data(DATA_FILE)
    peaks, thr = an.peak_hours(df)
    print(f"  Peak hours (threshold {thr}):\n{peaks.to_string()}")
    report = generate_reports(df)
    print(f"\n  Reports written to {report.parent}/")


def menu():
    stops, routes, buses, graph, sched, queues = build_system()
    if not DATA_FILE.exists():
        DATA_FILE.parent.mkdir(exist_ok=True)
        an.generate_sample_data().to_csv(DATA_FILE, index=False)
    df = an.load_data(DATA_FILE)
    while True:
        print("\n1 Validate vehicle  2 Validate route  3 Fastest path  4 Peak hours\n"
              "5 Route report  6 Generate all reports  7 Scrape a page  8 Next departures  0 Exit")
        c = input("Choice: ").strip()
        if c == "1":
            v = input("Registration: "); print("Valid" if validate("vehicle_reg", v) else "Invalid")
        elif c == "2":
            v = input("Route code: "); print("Valid" if validate("route_code", v) else "Invalid")
        elif c == "3":
            a, b = input("From stop id: ").strip(), input("To stop id: ").strip()
            p, m = graph.fastest(a, b); print(p or "No path", m or "")
        elif c == "4":
            p, t = an.peak_hours(df); print(p.to_string(), f"\nthreshold={t}")
        elif c == "5":
            print(an.route_summary(df).to_string())
        elif c == "6":
            print("Saved:", generate_reports(df))
        elif c == "7":
            url = input("URL (must allow scraping): ").strip()
            try:
                for t in scraper.scrape_tables(url)[:2]: print(t.head())
            except Exception as e:
                print("Could not scrape:", e)
        elif c == "8":
            for t, r, b in sched.upcoming(5): print(t, r, b)
        elif c == "0":
            break


if __name__ == "__main__":
    demo() if "--demo" in sys.argv else menu()
