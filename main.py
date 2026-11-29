# main.py
# Author: [River Sookralli]

from database import (
    all_orders,
    approve_request,
    reject_request,
    waiting_requests,
)
from settings import DB_FILE

print("Staff review")
for request in waiting_requests(DB_FILE):
    number = request["number"]
    print(f"Request {number}: {request['order_id']} to {request['new_address']}")
    answer = input("Approve? yes or no: ")
    if answer == "yes":
        print(approve_request(DB_FILE, number))
    elif answer == "no":
        print(reject_request(DB_FILE, number))
    else:
        print(f"Request {number} is still waiting.")

for order in all_orders(DB_FILE):
    print(order["order_id"], order["address"])
