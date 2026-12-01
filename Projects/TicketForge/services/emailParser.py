import os, json, textwrap
from model.supportTicket import SupportTicket
from dotenv import load_dotenv
from email.utils import parseaddr


# Wrap long model output at 80 columns instead of one endless line.
def pretty_print(*args):
    text = " ".join(str(arg) for arg in args)
    print(textwrap.fill(text, width=80))


load_dotenv("/Users/pranjalimhatre/Scaler/AdvancedAI/openAIKey.env")
api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    raise ValueError("OPENAI_API_KEY not found! Check the path to your openai_key.env file.")
pretty_print("API key loaded successfully.")

from openai import OpenAI

client = OpenAI(api_key=api_key)
MODEL = "gpt-5-nano"
pretty_print("OpenAI client ready. Model:", MODEL)

def parseEmail(fetched_message: dict[str, str]) -> dict:
    #print("Fetch message: " + json.dumps(fetched_message))
    _,sender_email = parseaddr(fetched_message.get("from",""))
    response = client.responses.parse(
        model=MODEL,
        input=[
            {"role": "system", "content":
                "Extract the support ticket from the customer message. Infer urgency from the tone. "
                "refund_amount is what the customer paid / wants back (0 if they aren't asking for one)."},
            {"role": "user", "content": fetched_message.get("body") + " email id: " + sender_email},
        ],
        text_format=SupportTicket          # <- hand the model OUR class
    )

    ticket = response.output_parsed          # <- already a validated SupportTicket, not text
    # print("Type of result:", type(ticket).__name__)
    # print(ticket, "\n")
    # print("category :", ticket.category, " (a guaranteed-valid Literal)")
    # print("urgency  :", ticket.urgency)
    # print("refund   :", ticket.refund_amount, "->", type(ticket.refund_amount).__name__)
    # print("order id :", ticket.order_id)
    # print("customer :", ticket.customer.name, "<" + ticket.customer.email + ">")

    return ticket