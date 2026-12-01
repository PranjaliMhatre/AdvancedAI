


from services.gmailScanner import get_gmail_service, fetch_messages
from services.emailParser import parseEmail
from services.ticketClient import convert_to_jira_params, create_jira_ticket

def main():
    service = get_gmail_service()
    messages = fetch_messages(service)
    if messages:
        for msg in messages:
            ticket = parseEmail(msg)
            # print("Type of result:", type(ticket).__name__)
            # print(ticket, "\n")
            # print("category :", ticket.category, " (a guaranteed-valid Literal)")
            # print("urgency  :", ticket.urgency)
            # print("refund   :", ticket.refund_amount, "->", type(ticket.refund_amount).__name__)
            # print("order id :", ticket.order_id)
            # print("customer :", ticket.customer.name, "<" + ticket.customer.email + ">")
            jiraParams = convert_to_jira_params(ticket)
            created = create_jira_ticket(jiraParams)
            print("Created ticket:", created.get("key"), "| ID:", created.get("id"))
            print("API URL:", created.get("self"))
    
if __name__ == "__main__":
    main()