"""Rule-based financial chatbot for Microsoft, Tesla and Apple (FY2023-FY2025).

Run `python chatbot.py` for the command-line version.
"""

import re
from pathlib import Path

import pandas as pd

DATA_FILE = Path(__file__).parent / "data" / "10k_financials.csv"

REVENUE = "Total Revenue (USD M)"
NET_INCOME = "Net Income (USD M)"
CASH_FLOW = "Cash Flow from Operating Activities (USD M)"

COMPANIES = ["Microsoft", "Tesla", "Apple"]

QUERIES = [
    "What is the total revenue?",
    "What is the net income?",
    "How has net income changed over the last year?",
    "What is the net profit margin?",
    "How has operating cash flow changed over the last year?",
]

EXIT_WORDS = {"quit", "exit", "bye"}

FALLBACK = (
    "Sorry, I can only provide information on predefined queries. "
    "Type 'help' to see them."
)

HELP = (
    "Ask one of these questions, or type its number:\n"
    + "\n".join(f"  {number}. {query}" for number, query in enumerate(QUERIES, 1))
    + "\nAdd a company to narrow the answer, e.g. 'What is the total revenue for Apple?'"
    + f"\nCompanies covered: {', '.join(COMPANIES)}."
)

data = pd.read_csv(DATA_FILE).sort_values(["Company", "Fiscal Year"])

_NAME = "(?:" + "|".join(company.lower() for company in COMPANIES) + ")"
# A company mention, optionally introduced by "for"/"of" and joined by "and".
_COMPANY_PHRASE = re.compile(rf"\b(?:(?:for|of) )?{_NAME}(?: (?:and )?{_NAME})*\b")


def _clean(text):
    """Lower-case and drop possessives, punctuation, 'the' and extra spaces."""
    text = text.lower().replace("\u2019", "'").replace("'s", "")
    words = re.sub(r"[^a-z0-9]+", " ", text).split()
    return " ".join(word for word in words if word != "the")


def parse_query(user_query):
    """Split input into (question without company names, companies to answer for)."""
    cleaned = _clean(user_query)
    named = [c for c in COMPANIES if re.search(rf"\b{c.lower()}\b", cleaned)]
    question = " ".join(_COMPANY_PHRASE.sub(" ", cleaned).split())

    # "3" means the third predefined query; "3 tesla" narrows it to Tesla.
    if question.isdigit() and 1 <= int(question) <= len(QUERIES):
        question = _clean(QUERIES[int(question) - 1])

    return question, named or COMPANIES


def _latest_two(company):
    rows = data[data["Company"] == company]
    return rows.iloc[-2], rows.iloc[-1]


def _money(value):
    return f"${value:,.0f} million"


def _period(row):
    return f"FY{row['Fiscal Year']}, ended {row['Period End']}"


def _value(company, column, label):
    _, latest = _latest_two(company)
    return f"{company}: {label} was {_money(latest[column])} ({_period(latest)})."


def _change(company, column, label):
    previous, latest = _latest_two(company)
    difference = latest[column] - previous[column]
    direction = "increased" if difference > 0 else "decreased" if difference < 0 else "did not change"
    percent = difference / abs(previous[column]) * 100
    return (
        f"{company}: {label} {direction} by {_money(abs(difference))} ({percent:+.1f}%), "
        f"from {_money(previous[column])} in FY{previous['Fiscal Year']} "
        f"to {_money(latest[column])} in FY{latest['Fiscal Year']}."
    )


def _margin(company):
    previous, latest = _latest_two(company)
    before = previous[NET_INCOME] / previous[REVENUE] * 100
    after = latest[NET_INCOME] / latest[REVENUE] * 100
    return (
        f"{company}: net profit margin was {after:.1f}% ({_period(latest)}), "
        f"compared with {before:.1f}% in FY{previous['Fiscal Year']}."
    )


def simple_chatbot(user_query):
    """Return the response for a predefined query."""
    if _clean(user_query) in {"help", "menu"}:
        return HELP

    question, companies = parse_query(user_query)

    if question == _clean("What is the total revenue?"):
        lines = [_value(c, REVENUE, "total revenue") for c in companies]
    elif question == _clean("What is the net income?"):
        lines = [_value(c, NET_INCOME, "net income") for c in companies]
    elif question == _clean("How has net income changed over the last year?"):
        lines = [_change(c, NET_INCOME, "net income") for c in companies]
    elif question == _clean("What is the net profit margin?"):
        lines = [_margin(c) for c in companies]
    elif question == _clean("How has operating cash flow changed over the last year?"):
        lines = [_change(c, CASH_FLOW, "operating cash flow") for c in companies]
    else:
        return FALLBACK

    return "\n".join(lines)


def main():
    print("Financial chatbot. Type 'quit' to leave.\n")
    print(HELP)
    while True:
        try:
            user_query = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if _clean(user_query) in EXIT_WORDS:
            break
        if user_query:
            print(f"Bot: {simple_chatbot(user_query)}")
    print("Goodbye.")


if __name__ == "__main__":
    main()
