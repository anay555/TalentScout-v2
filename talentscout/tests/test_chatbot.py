import unittest

from talentscout.chatbot import handle_user_message, initial_greeting
from talentscout.extractors import (extract_candidate_details,
                                    extract_field_value)
from talentscout.llm import AnthropicService
from talentscout.questions import (extract_technologies,
                                   generate_technical_questions)
from talentscout.session import initial_state


class TalentScoutFlowTests(unittest.TestCase):
    def setUp(self):
        self.state = initial_state()
        self.llm = AnthropicService(api_key=None, model="test", enabled=False)

    def test_initial_greeting_asks_first_question(self):
        greeting = initial_greeting()
        self.assertIn("Profile question 1 of 7", greeting)
        self.assertIn("full name", greeting.lower())

    def test_complete_fallback_flow(self):
        turns = [
            "Asha Mehta",
            "asha@example.com",
            "+91 98765 43210",
            "five years",
            "Senior Python Developer",
            "Bengaluru, India",
            "Python, Django, PostgreSQL, Docker, AWS",
            "answer 1",
            "answer 2",
            "answer 3",
            "answer 4",
            "answer 5",
        ]
        for turn in turns:
            reply = "".join(handle_user_message(self.state, turn, self.llm))

        self.assertTrue(self.state["ended"])
        self.assertEqual(self.state["stage"], "completed")
        self.assertEqual(len(self.state["technical_questions"]), 5)
        self.assertEqual(len(self.state["technical_answers"]), 5)
        self.assertIn("3-5 business days", reply)

    def test_bulk_profile_message_extracts_multiple_fields(self):
        text = (
            "Name: Asha Mehta; email: asha@example.com; phone: +91 98765 43210; "
            "experience: 5 years; role: Backend Engineer; location: Bengaluru, India; "
            "tech stack: Python, Django, PostgreSQL"
        )
        updates = extract_candidate_details(text, expected_field="name")
        self.assertEqual(updates["name"], "Asha Mehta")
        self.assertEqual(updates["email"], "asha@example.com")
        self.assertEqual(updates["experience"], "5 years")
        self.assertIn("Python", updates["tech_stack"])

    def test_invalid_email_reasks_email(self):
        self.state["candidate_info"]["name"] = "Asha Mehta"
        self.state["expected_field"] = "email"
        reply = "".join(handle_user_message(self.state, "not an email", self.llm))
        self.assertIn("valid email", reply.lower())
        self.assertEqual(self.state["expected_field"], "email")

    def test_textual_experience_is_supported(self):
        value, error = extract_field_value("experience", "five years")
        self.assertIsNone(error)
        self.assertEqual(value, "5 years")

    def test_stack_generation_handles_common_stacks(self):
        techs = extract_technologies("MERN, Docker, AWS")
        self.assertIn("mongodb", techs)
        self.assertIn("react", techs)
        self.assertIn("node", techs)
        questions = generate_technical_questions("MERN, Docker, AWS", "3 years")
        self.assertGreaterEqual(len(questions), 3)


if __name__ == "__main__":
    unittest.main()
