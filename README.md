# BCG-X-Chatbot

A prototype chatbot that answers predefined financial questions about Microsoft, Tesla and Apple, using figures from their 10-K filings for FY2023 to FY2025.

## How to run

Requires Python 3.10 or later.

```
pip install -r requirements.txt
python chatbot.py      # command line
python app.py          # web page at http://127.0.0.1:5000
python -m unittest discover -s tests -v
```

## Screenshots

The chat box normally has a fixed height and scrolls. It is expanded here to show each conversation in full.

### Start page

Click a question button or type a question. The drop-down list sets the company for the buttons.

![Start page with the five question buttons, the company list and the input box](docs/screenshots/01-home.png)

### Questions for all companies

With no company named, the answer covers Microsoft, Tesla and Apple.

![Total revenue and net income change answered for all three companies](docs/screenshots/02-all-companies.png)

### Questions for one company

Pick a company from the list before clicking a button, or name it in a typed question.

![Net profit margin for Apple, operating cash flow change for Microsoft and net income for Tesla](docs/screenshots/03-one-company.png)

### Unsupported questions and help

![A stock price question gets the fallback message, and help lists the supported questions](docs/screenshots/04-unsupported.png)

## How it works

1. `chatbot.py` loads `data/10k_financials.csv` with pandas.
2. The input is cleaned: case, punctuation, possessives, extra spaces and the word "the" are ignored.
3. Company names are picked out. If none is given, all three companies are answered.
4. `if`/`elif` statements match the remaining text to a predefined query.
5. The response is a fixed sentence template filled with figures calculated from the CSV.

Anything that does not match gets: "Sorry, I can only provide information on predefined queries."

The command line and the web page (`app.py`, `templates/index.html`) use the same `simple_chatbot` function.

## Predefined queries

| No. | Query | Answer |
|-----|-------|--------|
| 1 | What is the total revenue? | Revenue in the latest fiscal year |
| 2 | What is the net income? | Net income in the latest fiscal year |
| 3 | How has net income changed over the last year? | Change from FY2024 to FY2025, in USD and percent |
| 4 | What is the net profit margin? | Net income / revenue for FY2025 and FY2024 |
| 5 | How has operating cash flow changed over the last year? | Change from FY2024 to FY2025, in USD and percent |

You can also:

- Name one or more companies: `What is the total revenue for Apple?`, `What is Tesla's net income?`
- Type a query number: `3`, or `3 Tesla`
- Type `help` to list the queries, or `quit` to leave the command line

## Limitations

- **Fixed wording.** It does not understand rephrased questions or typos. "How much money did Apple make?" is not recognised.
- **No memory.** Each question is handled on its own, so follow-ups such as "And Tesla?" do not work.
- **Latest year only.** It cannot be asked about a particular year. Changes compare FY2025 with FY2024.
- **Limited data.** Three companies and three fiscal years. Total assets and liabilities are in the data but have no query.
- **Static data.** Figures come from the CSV file and are not fetched from the filings.
- **Different fiscal periods.** Microsoft's year ends in June, Apple's in late September and Tesla's in December, so comparisons across companies are not for identical periods.
- **No explanations.** Answers give figures without causes. One-off items can distort changes; for example, a one-time tax charge of about USD 10.2 billion reduced Apple's FY2024 net income, which raises its FY2025 growth.
- **Prototype only.** The web page runs on Flask's development server for local use and is not for deployment or investment advice.

## Testing

`tests/test_chatbot.py` checks the answers against figures taken from the CSV, the handling of different inputs, and the web endpoints. Results and a sample conversation are in `test_results.txt`.
