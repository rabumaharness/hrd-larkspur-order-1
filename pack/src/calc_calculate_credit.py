import datetime
from decimal import Decimal, ROUND_HALF_UP

def calculate_credit(c):
    # Retrieve parameters
    change_window_hours = c.param('change_window_hours')
    complaint_window_days = c.param('complaint_window_days')
    amount = c.param('amount')
    
    # Retrieve facts
    intent = c.fact('intent')
    within_change_window = c.fact('within_change_window')
    within_complaint_window = c.fact('within_complaint_window')
    
    # Validate necessary data
    if intent is None or within_change_window is None or within_complaint_window is None:
        raise ValueError("Missing required facts")
    
    # Determine credit amount based on intent and windows
    # Simple component replacement: return the total paid amount as credit
    # For complaints, return the full amount
    # For other intents, return 0
    if intent in ['complaint_missing', 'complaint_spoiled'] and within_complaint_window:
        credit_amount = amount
    elif intent == 'cancel' and within_change_window:
        credit_amount = amount
    elif intent == 'change_address' and within_change_window:
        credit_amount = amount
    elif intent == 'swap' and within_change_window:
        credit_amount = amount
    else:
        credit_amount = 0
    
    # Ensure non-negative and integer cents
    credit_cents = int(Decimal(str(credit_amount)).quantize(Decimal('1'), rounding=ROUND_HALF_UP))
    if credit_cents < 0:
        credit_cents = 0
    return credit_cents
