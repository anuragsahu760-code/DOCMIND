"""Small local checks for grounded prompt construction."""

import unittest

from generation.prompt import build_prompt


class PromptTests(unittest.TestCase):
    """Check that prompts include sources and the no-answer rule."""

    def test_prompt_contains_question_context_and_fallback(self) -> None:
        prompt = build_prompt("What is DocMind?", [{
            "filename": "notes.txt", "text": "A local document assistant."
        }])
        self.assertIn("What is DocMind?", prompt)
        self.assertIn("notes.txt", prompt)
        self.assertIn("I don't know based on the documents", prompt)

    def test_empty_context_is_explicit(self) -> None:
        self.assertIn("No document context", build_prompt("Question?", []))
