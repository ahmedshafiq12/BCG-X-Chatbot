"""Tests for the chatbot. Run `python -m unittest discover -s tests -v`."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import app
from chatbot import COMPANIES, FALLBACK, HELP, QUERIES, simple_chatbot


class PredefinedQueries(unittest.TestCase):
    def test_every_query_answers_all_companies(self):
        for query in QUERIES:
            with self.subTest(query=query):
                lines = simple_chatbot(query).splitlines()
                self.assertEqual([line.split(":")[0] for line in lines], COMPANIES)

    # Expected figures are typed in by hand from data/10k_financials.csv.
    def test_total_revenue(self):
        self.assertIn("$281,724 million", simple_chatbot("What is the total revenue for Microsoft?"))

    def test_net_income(self):
        self.assertIn("$112,010 million", simple_chatbot("What is the net income for Apple?"))

    def test_net_income_decrease(self):
        answer = simple_chatbot("How has net income changed over the last year for Tesla?")
        self.assertIn("decreased by $3,297 million (-46.5%)", answer)

    def test_net_margin(self):
        answer = simple_chatbot("What is the net profit margin for Apple?")
        self.assertIn("26.9%", answer)
        self.assertIn("24.0% in FY2024", answer)

    def test_cash_flow_increase(self):
        answer = simple_chatbot("How has operating cash flow changed over the last year for Microsoft?")
        self.assertIn("increased by $17,614 million (+14.9%)", answer)


class InputHandling(unittest.TestCase):
    def test_case_punctuation_and_spacing_are_ignored(self):
        self.assertEqual(
            simple_chatbot("  WHAT is the   total revenue "),
            simple_chatbot("What is the total revenue?"),
        )

    def test_possessive_company_name(self):
        expected = simple_chatbot("What is the total revenue for Apple?")
        self.assertEqual(simple_chatbot("What is Apple's total revenue?"), expected)
        self.assertEqual(simple_chatbot("What is Apple\u2019s total revenue?"), expected)

    def test_two_companies(self):
        answer = simple_chatbot("What is the net income for Apple and Tesla?")
        self.assertEqual([line.split(":")[0] for line in answer.splitlines()], ["Tesla", "Apple"])

    def test_query_number(self):
        self.assertEqual(simple_chatbot("1"), simple_chatbot(QUERIES[0]))
        self.assertEqual(simple_chatbot("3 Tesla"), simple_chatbot("How has Tesla's net income changed over the last year?"))

    def test_help(self):
        self.assertEqual(simple_chatbot("help"), HELP)

    def test_unsupported_input_gets_fallback(self):
        for query in [
            "",
            "0",
            "6",
            "Apple",
            "What is the stock price?",
            "What is the total revenue for Google?",
            "What is the total revenue for Apple and Google?",
            "What was the total revenue in 2023?",
        ]:
            with self.subTest(query=query):
                self.assertEqual(simple_chatbot(query), FALLBACK)


class WebApp(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_page_and_logo_load(self):
        for path in ["/", "/logo"]:
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)
                response.close()

    def test_ask(self):
        response = self.client.post("/ask", json={"query": QUERIES[0]})
        self.assertEqual(response.get_json()["answer"], simple_chatbot(QUERIES[0]))

    def test_bad_request(self):
        for body in [{}, {"query": ""}, {"query": 5}, ["query"]]:
            with self.subTest(body=body):
                self.assertEqual(self.client.post("/ask", json=body).status_code, 400)


if __name__ == "__main__":
    unittest.main()
