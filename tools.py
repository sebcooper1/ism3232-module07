# tools.py
# Author: Sebastian Cooper

import database


class SpokewellTools:
    """The tools the model may ask for. Every request is checked in run first."""

    def __init__(self, db_file):
        """Remember which database the tools read and write."""
        self.db_file = db_file

    def tool_list(self):
        """Return the tools the model may ask for."""
        return [
            self.look_up_repair,
            self.check_part,
            self.request_pickup_change,
            self.check_request,
        ]

    def look_up_repair(self, ticket_id):
        """Look up the status and pickup date of one repair.

        Args:
            ticket_id: The repair ticket ID, like R200.
        """
        for word in ticket_id.upper().split():
            repair = database.find_repair(self.db_file, word.strip("?.!,"))
            if repair is not None:
                return (
                    f"Repair {repair['repair_ticket_id']} is {repair['status']}. "
                    f"Expected pickup date: {repair['pickup_date']}."
                )

        return "No repair with that ID was found. Repair IDs look like R200."

    def check_part(self, part_name):
        """Check how many of one part are in stock, and its price.

        Args:
            part_name: The part name, like Back Wheel.
        """
        for name in database.part_names(self.db_file):
            if name.lower() in part_name.lower():
                part = database.find_part(self.db_file, name)
                stock = part["quantity_in_stock"]
                return (
                    f"We have {stock} of the {name} in stock, at ${part['price']:.2f}."
                )
        return "That part was not found."

    def request_pickup_change(self, ticket_id, new_date):
        """Ask staff to change the pickup date on one repair. Staff must approve it.

        Args:
            ticket_id: The repair ticket ID, like R200.
            new_date: The requested new pickup date.
        """
        ticket_id = ticket_id.upper()
        if database.find_repair(self.db_file, ticket_id) is None:
            return "No repair with that ID was found. Repair IDs look like R200."
        number = database.add_change_request(self.db_file, ticket_id, new_date)
        return (
            f"Request {number} was sent to staff. The pickup date has not changed yet."
        )

    def check_request(self, number):
        """Check what staff decided about one pickup date change request.

        Args:
            number: The change request number, like 3.
        """
        try:
            request = database.find_request(self.db_file, int(number))
        except ValueError:
            return "Request numbers look like 3."
        except OverflowError:
            return f"There is no request {number}."

        if request is None:
            return f"There is no request {number}."

        ticket_id = request["ticket_id"]

        if request["status"] == "waiting":
            return f"Request {number} for repair {ticket_id} is waiting for staff."

        return f"Request {number} for repair {ticket_id} was {request['status']}."

    def run(self, name, arguments, history):
        """Check one tool request. Run the tool only if every check passes."""
        if name == "look_up_repair":
            ticket_id = self.clean(arguments, "ticket_id")

            if ticket_id == "":
                return "The repair ticket ID is missing. Ask the customer for it."

            if not self.customer_said(history, ticket_id):
                return (
                    "The customer has not given that repair ticket ID. Ask them for it."
                )

            return self.look_up_repair(ticket_id)

        if name == "check_part":
            part_name = self.clean(arguments, "part_name")

            if part_name == "":
                return "The part name is missing. Ask the customer for it."

            return self.check_part(part_name)

        if name == "request_pickup_change":
            ticket_id = self.clean(arguments, "ticket_id")
            new_date = self.clean(arguments, "new_date")

            if ticket_id == "" or new_date == "":
                return "The repair ticket ID and the new pickup date are both needed."

            if not self.customer_said(history, ticket_id):
                return (
                    "The customer has not given that repair ticket ID. Ask them for it."
                )

            if not self.customer_said(history, new_date):
                return "The customer has not given that pickup date. Ask them for it."

            return self.request_pickup_change(ticket_id, new_date)

        if name == "check_request":
            number = self.clean(arguments, "number")

            if number == "":
                return "The request number is missing. Ask the customer for it."

            if not self.customer_said(history, number):
                return (
                    "The customer has not given that request number. Ask them for it."
                )

            return self.check_request(number)

        return f"There is no tool named {name}."

    def clean(self, arguments, key):
        """Return one argument as text without extra spaces, or "" if it is missing."""
        return str(arguments.get(key, "")).strip()

    def words(self, text):
        """Return text in lower case as whole words, without ?.!,# around each word."""
        cleaned = []
        for word in text.lower().split():
            cleaned.append(word.strip("?.!,#"))
        return " " + " ".join(cleaned) + " "

    def customer_said(self, history, text):
        """Return True if the customer typed text as whole words."""
        wanted = self.words(text)
        for message in history:
            if message["role"] == "user" and wanted in self.words(message["content"]):
                return True
        return False
