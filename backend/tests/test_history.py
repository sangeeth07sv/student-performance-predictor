import unittest
from unittest.mock import patch

from fastapi import HTTPException

from app.history import get_history, save_prediction


class HistoryTests(unittest.TestCase):
    @patch("app.history.database", return_value=[])
    def test_new_session_returns_no_history(self, database):
        self.assertEqual(get_history("a" * 64), [])
        database.assert_called_once_with("a" * 64)

    @patch("app.history.database", return_value=[{"id": 1}])
    def test_prediction_is_saved_with_correct_session(self, database):
        session = "b" * 64
        values = [12, 85, 70]
        result = save_prediction(values, session)
        self.assertEqual(result["history"], [{"id": 1}])
        self.assertGreater(result["prediction"]["estimate"], 0)
        database.assert_called_once_with(session, values, result["prediction"])

    @patch("app.history.database")
    def test_invalid_input_does_not_write(self, database):
        values = [12, 85, 70]
        values[0] = -1
        with self.assertRaises(HTTPException) as error:
            save_prediction(values, "c" * 64)
        self.assertEqual(error.exception.status_code, 422)
        database.assert_not_called()
