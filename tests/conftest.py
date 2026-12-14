import pytest


@pytest.fixture
def make_row():
    def _make(**overrides):
        row = {
            "person_age": 30, "person_income": 60000, "person_home_ownership": "RENT",
            "person_emp_length": 5.0, "loan_intent": "EDUCATION", "loan_grade": "B",
            "loan_amnt": 10000, "loan_int_rate": 11.5, "loan_status": 0,
            "loan_percent_income": 0.17, "cb_person_default_on_file": "N",
            "cb_person_cred_hist_length": 4,
        }
        row.update(overrides)
        return row
    return _make