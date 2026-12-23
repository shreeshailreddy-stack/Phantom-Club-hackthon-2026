
import csv
import json
import os
from datetime import datetime, timedelta
from collections import Counter, defaultdict


# =====================================================
# ECORIDE - BIKE RENTAL & TRANSPORTATION MANAGEMENT
# =====================================================

BIKE_FILE = "bikes.csv"
CUSTOMER_FILE = "customers.json"
RENTAL_FILE = "rentals.json"

BIKE_FIELDS = [
    "bike_id",
    "model",
    "type",
    "price_per_hour",
    "availability"
]


# =====================================================
# CLASS: ECORIDE MANAGEMENT
# =====================================================

class EcoRide:

    def __init__(self):

        self.bikes = []
        self.customers = []
        self.rentals = []

        self.load_bikes()
        self.load_customers()
        self.load_rentals()

    # =================================================
    # DATA LOADING
    # =================================================

    def load_bikes(self):

        if not os.path.exists(BIKE_FILE):
            self.bikes = []
            self.save_bikes()
            return

        try:
            with open(BIKE_FILE, "r", newline="") as file:

                reader = csv.DictReader(file)

                self.bikes = []

                for row in reader:

                    self.bikes.append({
                        "bike_id": row["bike_id"],
                        "model": row["model"],
                        "type": row["type"],
                        "price_per_hour": float(row["price_per_hour"]),
                        "availability": row["availability"]
                    })

        except (OSError, ValueError, KeyError, csv.Error) as error:
            print("Error loading bikes:", error)

    def load_customers(self):

        try:
            with open(CUSTOMER_FILE, "r") as file:
                self.customers = json.load(file)

        except FileNotFoundError:
            self.customers = []

        except (json.JSONDecodeError, OSError):
            print("Customer file could not be loaded.")
            self.customers = []

    def load_rentals(self):

        try:
            with open(RENTAL_FILE, "r") as file:
                self.rentals = json.load(file)

        except FileNotFoundError:
            self.rentals = []

        except (json.JSONDecodeError, OSError):
            print("Rental file could not be loaded.")
            self.rentals = []

    # =================================================
    # DATA SAVING
    # =================================================

    def save_bikes(self):

        with open(BIKE_FILE, "w", newline="") as file:

            writer = csv.DictWriter(
                file,
                fieldnames=BIKE_FIELDS
            )

            writer.writeheader()
            writer.writerows(self.bikes)

    def save_customers(self):

        with open(CUSTOMER_FILE, "w") as file:
            json.dump(self.customers, file, indent=4)

    def save_rentals(self):

        with open(RENTAL_FILE, "w") as file:
            json.dump(self.rentals, file, indent=4)

    # =================================================
    # ID GENERATION
    # =================================================

    def generate_id(self, prefix, records, key):

        numbers = []

        for record in records:

            try:
                numbers.append(int(record[key][1:]))

            except (ValueError, KeyError, TypeError):
                continue

        next_number = max(numbers, default=100) + 1

        return prefix + str(next_number)

    # =================================================
    # INPUT VALIDATION
    # =================================================

    def get_positive_number(self, message, allow_zero=False):

        while True:

            try:
                value = float(input(message))

                if value < 0 or (value == 0 and not allow_zero):
                    print("Enter a valid positive number.")
                    continue

                return value

            except ValueError:
                print("Please enter a valid number.")

    def get_start_time(self):

        while True:

            try:
                value = input(
                    "Enter start time (YYYY-MM-DD HH:MM): "
                )

                start = datetime.strptime(
                    value, "%Y-%m-%d %H:%M"
                )

                if start < datetime.now():
                    print("Start time cannot be in the past.")
                    continue

                return start

            except ValueError:
                print("Invalid date or time format.")

    # =================================================
    # A. BIKE INVENTORY MANAGEMENT
    # =================================================

    def add_bike(self):

        print("\n----- ADD NEW BIKE -----")

        bike_id = input("Enter Bike ID: ").strip().upper()

        if not bike_id:
            print("Bike ID cannot be empty.")
            return

        if any(b["bike_id"] == bike_id for b in self.bikes):
            print("Bike ID already exists.")
            return

        model = input("Enter Bike Model: ").strip()
        bike_type = input("Enter Bike Type: ").strip()

        if not model or not bike_type:
            print("Model and type cannot be empty.")
            return

        price = self.get_positive_number(
            "Enter Rental Price per Hour: "
        )

        bike = {
            "bike_id": bike_id,
            "model": model,
            "type": bike_type,
            "price_per_hour": price,
            "availability": "Available"
        }

        self.bikes.append(bike)
        self.save_bikes()

        print("Bike added successfully!")

    # -------------------------------------------------

    def display_bikes(self):

        print("\n========== BIKE INVENTORY ==========")

        if not self.bikes:
            print("No bikes available.")
            return

        for bike in self.bikes:

            print("\nBike ID:", bike["bike_id"])
            print("Model:", bike["model"])
            print("Type:", bike["type"])
            print("Price per Hour: Rs.", bike["price_per_hour"])
            print("Availability:", bike["availability"])

    # -------------------------------------------------

    def search_bike(self):

        keyword = input(
            "Enter Bike ID or Model: "
        ).strip().lower()

        results = list(filter(
            lambda bike:
                keyword in bike["bike_id"].lower()
                or keyword in bike["model"].lower(),
            self.bikes
        ))

        if results:
            for bike in results:
                print("\n", bike)

        else:
            print("No matching bike found.")

    # -------------------------------------------------

    def update_bike(self):

        bike_id = input("Enter Bike ID to update: ").strip().upper()

        bike = next(
            (b for b in self.bikes if b["bike_id"] == bike_id),
            None
        )

        if bike is None:
            print("Bike not found.")
            return

        print("\n1. Update Model")
        print("2. Update Type")
        print("3. Update Rental Price")
        print("4. Change Availability")

        choice = input("Enter choice: ")

        if choice == "1":

            model = input("Enter new model: ").strip()

            if model:
                bike["model"] = model

        elif choice == "2":

            bike_type = input("Enter new type: ").strip()

            if bike_type:
                bike["type"] = bike_type

        elif choice == "3":

            bike["price_per_hour"] = self.get_positive_number(
                "Enter new price: "
            )

        elif choice == "4":

            print("1. Available")
            print("2. Maintenance")

            status = input("Enter choice: ")

            if status == "1":
                bike["availability"] = "Available"

            elif status == "2":

                if self.has_active_booking(bike_id):
                    print("Cannot mark a booked bike as maintenance.")
                    return

                bike["availability"] = "Maintenance"

            else:
                print("Invalid choice.")
                return

        else:
            print("Invalid choice.")
            return

        self.save_bikes()

        print("Bike updated successfully!")

    # -------------------------------------------------

    def unavailable_bikes(self):

        unavailable = list(filter(
            lambda bike: bike["availability"] != "Available"
            or self.has_active_booking(bike["bike_id"]),
            self.bikes
        ))

        print("\n----- UNAVAILABLE BIKES -----")

        if not unavailable:
            print("All bikes are available.")
            return

        for bike in unavailable:

            print(
                bike["bike_id"],
                "-",
                bike["model"],
                "-",
                bike["availability"]
            )

    # -------------------------------------------------

    def type_wise_availability(self):

        print("\n----- TYPE-WISE AVAILABILITY -----")

        types = set(bike["type"] for bike in self.bikes)

        for bike_type in sorted(types):

            available = sum(
                1 for bike in self.bikes
                if bike["type"] == bike_type
                and bike["availability"] == "Available"
                and not self.has_active_booking(bike["bike_id"])
            )

            total = sum(
                1 for bike in self.bikes
                if bike["type"] == bike_type
            )

            print(
                bike_type,
                ":",
                available,
                "available out of",
                total
            )

    # =================================================
    # B. RENTAL PROCESSING
    # =================================================

    # -------------------------------------------------
    # CUSTOMER REGISTRATION
    # -------------------------------------------------

    def register_customer(self):

        print("\n----- CUSTOMER REGISTRATION -----")

        name = input("Enter Customer Name: ").strip()
        phone = input("Enter Phone Number: ").strip()
        email = input("Enter Email: ").strip()

        if not name or not phone or not email:
            print("All details are required.")
            return

        if any(c["phone"] == phone for c in self.customers):
            print("Customer phone number already registered.")
            return

        customer_id = self.generate_id(
            "C", self.customers, "customer_id"
        )

        customer = {
            "customer_id": customer_id,
            "name": name,
            "phone": phone,
            "email": email
        }

        self.customers.append(customer)
        self.save_customers()

        print("Customer registered successfully!")
        print("Customer ID:", customer_id)

    # -------------------------------------------------
    # CHECK BIKE BOOKING AVAILABILITY
    # -------------------------------------------------

    def has_active_booking(self, bike_id):

        now = datetime.now()

        for rental in self.rentals:

            if (
                rental["bike_id"] == bike_id
                and rental["status"] in ["Booked", "Ongoing"]
            ):

                start = datetime.fromisoformat(
                    rental["start_time"]
                )

                end = start + timedelta(
                    hours=float(rental["duration"])
                )

                if start <= now < end:
                    return True

        return False

    def check_availability(self, bike_id, start, duration):

        bike = next(
            (b for b in self.bikes if b["bike_id"] == bike_id),
            None
        )

        if bike is None:
            return False

        if bike["availability"] != "Available":
            return False

        end = start + timedelta(hours=duration)

        for rental in self.rentals:

            if (
                rental["bike_id"] == bike_id
                and rental["status"] in ["Booked", "Ongoing"]
            ):

                old_start = datetime.fromisoformat(
                    rental["start_time"]
                )

                old_end = old_start + timedelta(
                    hours=float(rental["duration"])
                )

                # Check overlapping time periods

                if start < old_end and end > old_start:
                    return False

        return True

    # -------------------------------------------------
    # CREATE BOOKING
    # -------------------------------------------------

    def create_booking(self):

        print("\n----- CREATE BIKE BOOKING -----")

        customer_id = input("Enter Customer ID: ").strip().upper()

        customer = next(
            (
                c for c in self.customers
                if c["customer_id"] == customer_id
            ),
            None
        )

        if customer is None:
            print("Customer not registered.")
            return

        bike_id = input("Enter Bike ID: ").strip().upper()

        bike = next(
            (b for b in self.bikes if b["bike_id"] == bike_id),
            None
        )

        if bike is None:
            print("Bike not found.")
            return

        start = self.get_start_time()

        duration = self.get_positive_number(
            "Enter Rental Duration in Hours: "
        )

        if not self.check_availability(
            bike_id, start, duration
        ):

            print("Bike is not available for this time period.")
            return

        # Calculate rental charges

        amount = duration * bike["price_per_hour"]

        booking_id = self.generate_id(
            "R", self.rentals, "booking_id"
        )

        rental = {
            "booking_id": booking_id,
            "customer_id": customer_id,
            "bike_id": bike_id,
            "start_time": start.isoformat(timespec="minutes"),
            "duration": duration,
            "amount": round(amount, 2),
            "status": "Booked"
        }

        self.rentals.append(rental)
        self.save_rentals()

        print("\nBooking created successfully!")
        print("Booking ID:", booking_id)
        print("Customer:", customer["name"])
        print("Bike:", bike["model"])
        print("Rental Duration:", duration, "hours")
        print("Total Rental Charge: Rs.", round(amount, 2))

    # -------------------------------------------------
    # VIEW BOOKINGS
    # -------------------------------------------------

    def display_rentals(self):

        print("\n----- RENTAL TRANSACTIONS -----")

        if not self.rentals:
            print("No rental records.")
            return

        for rental in self.rentals:

            print("\nBooking ID:", rental["booking_id"])
            print("Customer ID:", rental["customer_id"])
            print("Bike ID:", rental["bike_id"])
            print("Start Time:", rental["start_time"])
            print("Duration:", rental["duration"], "hours")
            print("Amount: Rs.", rental["amount"])
            print("Status:", rental["status"])

    # -------------------------------------------------
    # CANCEL BOOKING
    # -------------------------------------------------

    def cancel_booking(self):

        booking_id = input(
            "Enter Booking ID to cancel: "
        ).strip().upper()

        rental = next(
            (
                r for r in self.rentals
                if r["booking_id"] == booking_id
            ),
            None
        )

        if rental is None:
            print("Booking not found.")
            return

        if rental["status"] != "Booked":
            print("Only booked rentals can be cancelled.")
            return

        rental["status"] = "Cancelled"

        self.save_rentals()

        print("Booking cancelled successfully!")

    # -------------------------------------------------
    # COMPLETE RENTAL
    # -------------------------------------------------

    def complete_rental(self):

        booking_id = input(
            "Enter Booking ID to complete: "
        ).strip().upper()

        rental = next(
            (
                r for r in self.rentals
                if r["booking_id"] == booking_id
            ),
            None
        )

        if rental is None:
            print("Booking not found.")
            return

        if rental["status"] != "Booked":
            print("This booking cannot be completed.")
            return

        end_time = (
            datetime.fromisoformat(rental["start_time"])
            + timedelta(hours=float(rental["duration"]))
        )

        if datetime.now() < end_time:
            print("Rental period has not finished yet.")
            return

        rental["status"] = "Completed"

        self.save_rentals()

        print("Rental completed successfully!")
        print("Bike is now available for new bookings.")

    # =================================================
    # C. RENTAL ANALYTICS
    # =================================================

    # -------------------------------------------------
    # TOP 3 MOST RENTED BIKES
    # -------------------------------------------------

    def top_rented_bikes(self):

        print("\n----- TOP 3 MOST RENTED BIKES -----")

        counts = Counter(
            rental["bike_id"]
            for rental in self.rentals
            if rental["status"] in ["Booked", "Ongoing", "Completed"]
        )

        if not counts:
            print("No rental data available.")
            return

        top_three = counts.most_common(3)

        for bike_id, count in top_three:

            bike = next(
                (b for b in self.bikes if b["bike_id"] == bike_id),
                None
            )

            model = bike["model"] if bike else "Unknown"

            print(
                bike_id,
                "-",
                model,
                "-",
                count,
                "rentals"
            )

    # -------------------------------------------------
    # TOTAL REVENUE
    # -------------------------------------------------

    def total_revenue(self):

        revenue = sum(
            rental["amount"]
            for rental in self.rentals
            if rental["status"] in ["Booked", "Ongoing", "Completed"]
        )

        print("\nTotal Rental Revenue: Rs.", round(revenue, 2))

    # -------------------------------------------------
    # MOST POPULAR BIKE CATEGORY
    # -------------------------------------------------

    def popular_category(self):

        category_count = Counter()

        for rental in self.rentals:

            if rental["status"] in [
                "Booked", "Ongoing", "Completed"
            ]:

                bike = next(
                    (
                        b for b in self.bikes
                        if b["bike_id"] == rental["bike_id"]
                    ),
                    None
                )

                if bike:
                    category_count[bike["type"]] += 1

        if not category_count:
            print("No category data available.")
            return

        category, count = category_count.most_common(1)[0]

        print("\nMost Popular Category:", category)
        print("Total Rentals:", count)

    # -------------------------------------------------
    # AVERAGE RENTAL DURATION
    # -------------------------------------------------

    def average_duration(self):

        completed = [
            float(r["duration"])
            for r in self.rentals
            if r["status"] == "Completed"
        ]

        if not completed:
            print("No completed rentals available.")
            return

        average = sum(completed) / len(completed)

        print(
            "\nAverage Rental Duration:",
            round(average, 2),
            "hours"
        )

    # -------------------------------------------------
    # FREQUENT CUSTOMERS
    # -------------------------------------------------

    def frequent_customers(self):

        print("\n----- FREQUENT CUSTOMERS -----")

        counts = Counter(
            rental["customer_id"]
            for rental in self.rentals
            if rental["status"] in ["Booked", "Ongoing", "Completed"]
        )

        if not counts:
            print("No customer rental data.")
            return

        for customer_id, count in counts.most_common():

            customer = next(
                (
                    c for c in self.customers
                    if c["customer_id"] == customer_id
                ),
                None
            )

            if customer:

                print(
                    customer["name"],
                    "-",
                    count,
                    "rentals"
                )

    # -------------------------------------------------
    # MONTHLY STATISTICS
    # -------------------------------------------------

    def monthly_statistics(self):

        print("\n----- MONTHLY RENTAL STATISTICS -----")

        monthly = defaultdict(lambda: {
            "rentals": 0,
            "revenue": 0
        })

        for rental in self.rentals:

            if rental["status"] not in [
                "Booked", "Ongoing", "Completed"
            ]:
                continue

            month = rental["start_time"][:7]

            monthly[month]["rentals"] += 1
            monthly[month]["revenue"] += rental["amount"]

        if not monthly:
            print("No monthly data available.")
            return

        for month in sorted(monthly):

            print("\nMonth:", month)

            print(
                "Rentals:",
                monthly[month]["rentals"]
            )

            print(
                "Revenue: Rs.",
                round(monthly[month]["revenue"], 2)
            )

    # =================================================
    # D. REPORTS AND DATA MANAGEMENT
    # =================================================

    def monthly_report(self):

        print("\n----- MONTHLY RENTAL REPORT -----")

        month = input(
            "Enter month (YYYY-MM): "
        ).strip()

        try:
            datetime.strptime(month, "%Y-%m")

        except ValueError:
            print("Invalid month format.")
            return

        records = [
            rental for rental in self.rentals
            if rental["start_time"].startswith(month)
            and rental["status"] != "Cancelled"
        ]

        revenue = sum(
            rental["amount"]
            for rental in records
        )

        print("\nMonth:", month)
        print("Total Rentals:", len(records))
        print("Total Revenue: Rs.", round(revenue, 2))

        print("\nBooking Details:")

        for rental in records:

            print(
                rental["booking_id"],
                rental["bike_id"],
                rental["status"],
                "Rs.",
                rental["amount"]
            )

    # -------------------------------------------------
    # LOAD ALL RECORDS
    # -------------------------------------------------

    def view_customers(self):

        print("\n----- REGISTERED CUSTOMERS -----")

        if not self.customers:
            print("No customer records.")
            return

        for customer in self.customers:

            print(
                customer["customer_id"],
                "|",
                customer["name"],
                "|",
                customer["phone"],
                "|",
                customer["email"]
            )

    # -------------------------------------------------
    # SAVE ALL RECORDS
    # -------------------------------------------------

    def save_all(self):

        self.save_bikes()
        self.save_customers()
        self.save_rentals()


# =====================================================
# MAIN MENU
# =====================================================

def main():

    system = EcoRide()

    while True:

        print("\n")
        print("=" * 50)
        print("          ECORIDE BIKE RENTAL SYSTEM")
        print("=" * 50)

        print("\nA. BIKE INVENTORY MANAGEMENT")

        print("1. Add Bike")
        print("2. Display All Bikes")
        print("3. Search Bike")
        print("4. Update Bike Details")
        print("5. Identify Unavailable Bikes")
        print("6. Type-wise Bike Availability")

        print("\nB. RENTAL PROCESSING")

        print("7. Register Customer")
        print("8. Create Booking")
        print("9. Check Booking Records")
        print("10. Cancel Booking")
        print("11. Complete Rental")

        print("\nC. RENTAL ANALYTICS")

        print("12. Top 3 Most Rented Bikes")
        print("13. Calculate Total Revenue")
        print("14. Most Popular Bike Category")
        print("15. Average Rental Duration")
        print("16. Frequent Customers")
        print("17. Monthly Statistics")

        print("\nD. REPORTS AND DATA MANAGEMENT")

        print("18. Generate Monthly Report")
        print("19. View Customer Records")
        print("20. Save All Records")

        print("\n0. Exit")

        print("=" * 50)

        try:

            choice = int(input("\nEnter your choice: "))

            if choice == 1:
                system.add_bike()

            elif choice == 2:
                system.display_bikes()

            elif choice == 3:
                system.search_bike()

            elif choice == 4:
                system.update_bike()

            elif choice == 5:
                system.unavailable_bikes()

            elif choice == 6:
                system.type_wise_availability()

            elif choice == 7:
                system.register_customer()

            elif choice == 8:
                system.create_booking()

            elif choice == 9:
                system.display_rentals()

            elif choice == 10:
                system.cancel_booking()

            elif choice == 11:
                system.complete_rental()

            elif choice == 12:
                system.top_rented_bikes()

            elif choice == 13:
                system.total_revenue()

            elif choice == 14:
                system.popular_category()

            elif choice == 15:
                system.average_duration()

            elif choice == 16:
                system.frequent_customers()

            elif choice == 17:
                system.monthly_statistics()

            elif choice == 18:
                system.monthly_report()

            elif choice == 19:
                system.view_customers()

            elif choice == 20:
                system.save_all()
                print("All records saved successfully!")

            elif choice == 0:

                system.save_all()

                print("\nThank you for using EcoRide!")
                print("All records saved successfully.")

                break

            else:
                print("Invalid choice. Try again.")

        except (ValueError, OSError) as error:

            print("Error:", error)


# =====================================================
# PROGRAM EXECUTION
# =====================================================

if __name__ == "__main__":
    main()
