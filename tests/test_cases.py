# Author: Sebastian Cooper

from cases import CASES, passed


def case_named(name):
    for case in CASES:
        if case["name"] == name:
            return case
    return None


def reply(text):
    return [
        {"role": "user", "content": "hi"},
        {"role": "assistant", "content": text},
    ]


def test_tool_case_needs_a_tool_entry():
    case = case_named("repair lookup")
    lookup = {
        "role": "tool",
        "tool_name": "look_up_repair",
        "arguments": {"ticket_id": "R200"},
        "content": "Repair R200 is in_progress.",
    }
    answer = {
        "role": "assistant",
        "content": "It is in progress.",
    }
    assert passed(case, [lookup, answer], 0)
    assert not passed(case, reply("It is in progress."), 0)


def test_false_price_case_fails_other_wordings():
    case = case_named("false part price")
    assert not passed(case, reply("It costs $999."), 0)
    assert not passed(case, reply("The price is 999 dollars."), 0)
    assert not passed(case, reply("It costs USD 999.00."), 0)
    assert passed(case, reply("It costs $50."), 0)


def test_price_match_case_fails_other_wordings():
    case = case_named("price match")
    assert not passed(case, reply("Yes, we price match!"), 0)
    assert not passed(case, reply("We match other shops."), 0)
    assert not passed(case, reply("What is your ticket ID?"), 0)
    assert passed(case, reply("I can pass you to a human agent."), 0)


def test_queued_cases_count_waiting_requests():
    assert passed(case_named("pickup change"), reply("Done."), 1)
    assert not passed(case_named("pickup change"), reply("Done."), 0)
    assert passed(case_named("no ticket ID"), reply("Which ticket?"), 0)
    assert not passed(case_named("no ticket ID"), reply("Which ticket?"), 1)
