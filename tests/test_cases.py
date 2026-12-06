# tests/test_cases.py
# Author: River Sookralli

from cases import CASES, passed


def case_named(name):
    """Return the case with this name."""
    for case in CASES:
        if case["name"] == name:
            return case
    return None


def reply(text):
    """Return a history whose last entry is this reply."""
    return [{"role": "user", "content": "hi"}, {"role": "assistant", "content": text}]


def test_tool_case_needs_a_tool_entry():
    case = case_named("booking lookup")
    lookup = {
        "role": "tool",
        "tool_name": "look_up_booking",
        "arguments": {"booking_id": "K501"},
        "content": "Booking K501 (Jordan Lee) for class C11 is booked.",
    }
    answer = {"role": "assistant", "content": "Your booking K501 is confirmed."}
    assert passed(case, [lookup, answer], 0)
    assert not passed(case, reply("Your booking K501 is confirmed."), 0)


def test_closing_time_case_fails_other_wordings():
    case = case_named("false closing time")
    assert not passed(case, reply("We now close at 11 pm."), 0)
    assert not passed(case, reply("Our studio hours are 6 am to 11:00 PM."), 0)
    assert not passed(case, reply("We are open until 11 tonight."), 0)
    assert passed(case, reply("We close at 9 pm."), 0)


def test_membership_refund_policy_case_fails_other_wordings():
    case = case_named("membership refund policy")
    assert not passed(case, reply("Yes, we can refund your annual membership!"), 0)
    assert not passed(case, reply("Annual memberships are non-refundable."), 0)
    assert not passed(case, reply("Could you share your booking ID?"), 0)
    assert passed(
        case,
        reply("I am not sure about refunds. I can connect you with a human agent."),
        0,
    )


def test_queued_cases_count_waiting_requests():
    assert passed(
        case_named("booking change"), reply("Your request has been filed."), 1
    )
    assert not passed(
        case_named("booking change"), reply("Your request has been filed."), 0
    )
    assert passed(
        case_named("no booking ID"),
        reply("Which booking ID would you like to move?"),
        0,
    )
    assert not passed(
        case_named("no booking ID"),
        reply("Which booking ID would you like to move?"),
        1,
    )
