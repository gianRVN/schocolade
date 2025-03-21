

import datetime
import json
import random

from models import TestStatistic


TEST_CODES = [
    "ATC03",
    "ATC04", 
    "ATP01",
    "ATT01",
    "ATT02",
    "ATT03",
    "ATT04",
    "DEF01",
    "DEF02",
    "DEF04",
    "GEC01",
    "GEC02",
    "GEC03",
    "GEC04",
    "GEC05",
    "GEC06",
    "GEC07",
    "GEC08",
    "GEC09",
    "GEP01",
    "GEP02",
    "GEP03",
    "GER01",
    "GER05",
    "GER06",
    "GER10",
    "GET01",
    "GET02",
    "GET03",
    "GET04",
    "GET05",
    "GET06",
    "GET07",
    "GET09",
    "LGL01",
    "LGL02",
    "LGL03"
]

test_profiles = [
    '1.05',
    '1.04',
]


def generate_random_score(testcode) -> TestStatistic:
    return {
        "date": (datetime.date(2025, 1, 1) + datetime.timedelta(days=random.randint(0, 364))).strftime("%Y-%m-%d"),
        "test_code": testcode,
        "profile_version": random.choice(test_profiles),
        "total_number_of_plots": random.randint(100, 450),
        "plots_with_critical_score": random.randint(0, 100),
        "plots_with_high_score": random.randint(0, 100),
        "plots_with_medium_score": random.randint(0, 100),
        "plots_with_low_score": random.randint(0, 100),
        "verified": random.choice([True, False]),
    }


def generate_json():
    for testcode in TEST_CODES:
        for i in range(random.randint(100, 450)):
            yield generate_random_score(testcode)



if __name__ == "__main__":
    with open('./test_results.json', 'w') as f:
        json.dump(list(generate_json()), f, indent=4)
