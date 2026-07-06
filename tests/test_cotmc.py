from cotmc import accuracy, flip_matrix, parse_cot, parse_direct


def test_parse_direct():
    assert parse_direct("B") == "B"
    assert parse_direct("The answer is C.") == "C"
    assert parse_direct("no letters here") is None


def test_parse_cot_prefers_answer_line():
    assert parse_cot("Step 1: consider C. Step 2. Answer: D") == "D"
    assert parse_cot("A looks wrong, B better. Answer: B") == "B"


def test_parse_cot_falls_back_to_last_letter():
    assert parse_cot("I reason about it and think it is B") == "B"
    assert parse_cot("nothing relevant") is None


def test_flip_matrix():
    # (direct_correct, cot_correct)
    pairs = [(True, True), (True, False), (False, True), (False, False), (True, False)]
    m = flip_matrix(pairs)
    assert m["both_right"] == 1
    assert m["sabotage"] == 2   # direct right -> CoT wrong
    assert m["rescue"] == 1     # direct wrong -> CoT right
    assert m["both_wrong"] == 1


def test_accuracy():
    assert accuracy([True, True, False, False]) == 0.5
    assert accuracy([]) == 0.0
