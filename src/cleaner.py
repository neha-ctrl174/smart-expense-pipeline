import re

MERCHANT_ALIASES = {
    "swiggy": "Swiggy",
    "zomato": "Zomato",
    "amazon": "Amazon",
    "uber": "Uber",
    "netflix": "Netflix",
    "airtel": "Airtel",
    "tata play": "Tata Play"
}

def clean_merchant_name(raw_note, fallback_subcategory="General Expense"):
    """
    Extracts and standardizes clean merchant names from both:
    1) Raw bank/UPI strings (e.g., 'UPI/438291048/SWIGGY BANGALORE/swiggypay@okicici')
    2) Manual expense notes (e.g., 'Idli medu Vada mix 2 plates')
    """
    text = (raw_note or "").strip()
    if not text:
        return (fallback_subcategory or "General Expense").strip().title()

    # Case 1: Raw UPI / Bank delimited string (e.g., UPI/123456/MERCHANT/OKAXIS or UPI-123456-MERCHANT)
    if text.upper().startswith(("UPI/", "UPI-", "IMPS/", "NEFT/")):
        parts = re.split(r"[/-]", text)
        # Filter out 'UPI', pure digits (ref IDs), and UPI handles containing '@'
        candidates = [
            p.strip() for p in parts
            if p.strip()
            and p.strip().upper() not in {"UPI", "IMPS", "NEFT", "PAYTM", "GPAY", "PHONEPE"}
            and not p.strip().isdigit()
            and "@" not in p
        ]
        if candidates:
            text = candidates[0]

    # Remove common city suffixes and extra whitespace
    text = re.sub(r"\b(BANGALORE|BENGALURU|MUMBAI|DELHI|HYDERABAD|CHENNAI|UDUPI|MANIPAL|INDIA)\b", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s+", " ", text).strip(" -_/")

    # Check canonical brand aliases (case-insensitive partial match)
    lowered = text.lower()
    for keyword, canonical_name in MERCHANT_ALIASES.items():
        if keyword in lowered:
            return canonical_name

    return text.title() if text else "General Expense"


# Quick self-test when running `python src/cleaner.py` directly
if __name__ == "__main__":
    sample_inputs = [
        "UPI/43829104821/SWIGGY BANGALORE/swiggypay@okicici",
        "UPI-49201847291-ZOMATO ONLINE ORDER-PAYTM",
        "UPI/50192837465/MANIPAL FOOD COURT/q982341@ybl",
        "Tata Play recharge",
        "Idli medu Vada mix 2 plates",
        ""
    ]
    for item in sample_inputs:
        print(f"RAW: {item!r:52} -> CLEAN: {clean_merchant_name(item)}")