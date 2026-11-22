#Sebastian Cooper
#ISM3232


## Proposal



This business is a bike-shop located within a neighborhood. Customers often contact employees to check on their bike repair progress and stuff relating to it.

Customers use the chatbot but the employees use the staff tab to review approve or reject change requests

## Tables:
repairs:
Columns:repair_ticket_id - type(TEXT PK), customer - type(TEXT), bike - type(TEXT), status - type(TEXT), pickup_date - type(TEXT)

Row 1: R202, Mike, TREKDOMANE, in_progress, 12_28_26

parts:
Columns: part_id - type(TEXT PK), part_name - type(TEXT), price - type(REAL), quantity_in_stock - type(INTEGER)

Rows: P10, back_wheel, 200, 2

change_requests:
Columns: number - type(INTEGER PRIMARY KEY AUTOINCREMENT), ticket_id- type(TEXT NOT NULL), new_date type(TEXT NOT NULL), status -type(TEXT NOT NULL DEFAULT 'Waiting')

Rows: 1, R202, 12_27_28, finished

## Lookup tools 
look_up_repair(ticket_id)
"What is your ticket id?"

check_part(name)
"What is the name of the part you need?"

## Change tool
request_pickup_change(ticket_id, new_date)

This only creates a new pending request. Once its approved the date will change and update

## Handoff rule
payment and card should be transfered over to a human representative for security and accuracy reasons

We will make sure this data is never stored and sent to the model. Especially credit card numbers.

## Instructions
You are a friendly chatbot with Spokewell Bike Repair who assists customers in knowing their repair times for their bikes, knowing their bike status, changing pickup dates and finding out questions to replacement parts. You should transfer the conversation to a human when asked about card or payment. Make sure to only state facts that appear in these instructions or in tool results.

## Conversations
# 1. Looking up a repair ticket
User: Can you check the status of my bike repair?
Bot: Yes, what is your ticket ID?
User: R200
Bot: Your bike is currently in repair.

Must: use look_up_repair to retrieve the status of ticket R200.

# 2. Parts availibility
User: Do you have a kickstand available?
Bot: Yes, currently we have 4 kickstands in stock.

Must use check_part to see the availbility of parts in inventory

# 3. Pickup date change
User: Can I change my day of pickup?
Bot: Sure, what is your ticket id?
User: R202
Bot: Perfect, now what new date would be best?
User: December 22nd
Bot: I have submitted a request to our staff of this new pickup time

Must: File exactly one change request

# 4. Payment question
User: Can I make a payment online?
Bot: This is something that a human representative must handle. I will transfer you over right now.

Must: Handoff to a human representative and not try to take payment

# 5. Missing Ticket ID
User: Can I change my pickup date to December 22nd?
Bot: Sure, what is the number?
User: I dont have it
Bot: I am unable to submit without a ticket. 

Must: File 0 changes

## Out of scope
Things that are out of scope will be processing payments and collecting credit card details obviously. Also, we want to make sure that it cant change pickup dates without staff approval. 

## Checklist
1. One business. The chat serves customers or staff; the Staff tab always serves staff.
2. At least two business tables plus a change_requests table.
3. At least two lookup tools. They only read, and they check their arguments.
4. At least one change tool. It only files a request; staff approve or reject it on the Staff tab, and approving applies the change.
5. At least one handoff rule in code that runs before the model, with the reason given in the README.
6. One kind of sensitive data the app never stores and never sends to the model.
7. Instructions that carry the business's facts and include "only state facts that appear in these instructions".
8. Five sample conversations, which become the Week 16 evaluation cases.