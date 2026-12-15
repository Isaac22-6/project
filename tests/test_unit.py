"""Unit tests — each function on small inputs you can check by hand.

Write tests like these for the functions in your project.
"""

import pandas as pd

from project import (
    clean_salary,
    create_table,
    merge_tables,
    read_salary,
    shout,
    word_count,
)

def test_create_table():
    url = "https://www.basketball-reference.com/leagues/NBA_2027_per_game.html"
    df = create_table(url)
    assert isinstance(df, pd.DataFrame)
    assert not df.empty

def test_merge_tables():
    player_stats = pd.DataFrame(
        {
            "Player": ["A. Player", "B. Player"],
            "PPG": [10.5, 20.0],
        }
    )
    salaries = pd.DataFrame(
        {
            "Player": ["B. Player", "C. Player"],
            "Salary": [2_000_000, 3_000_000],
        }
    )

    merged = merge_tables(player_stats, salaries)

    expected = pd.DataFrame(
        {
            "Player": ["B. Player"],
            "PPG": [20.0],
            "Salary": [2_000_000],
        }
    )
    pd.testing.assert_frame_equal(merged, expected)

def test_clean_salary():
    assert clean_salary("$4,000,000") == 4000000
    assert clean_salary("$5,000,000") == 5000000
def test_read_salary():
    assert read_salary(4000000) == "$4.00M"
    assert read_salary(4100000) == "$4.10M"
   




def test_word_count():
    assert word_count("one two three") == 3
    assert word_count("  extra   spaces  ") == 2


def test_word_count_empty():
    assert word_count("") == 0


def test_shout():
    assert shout("hello") == "HELLO!"
    assert shout("  trim me ") == "TRIM ME!"
