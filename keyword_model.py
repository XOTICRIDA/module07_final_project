# keyword_model.py
# Author: River Sookralli

import re

DAYS = (
    "monday",
    "tuesday",
    "wednesday",
    "thursday",
    "friday",
    "saturday",
    "sunday",
)


def _extract_day(text: str) -> str:
    lowered = text.lower()
    for day in DAYS:
        if day in lowered:
            return day.capitalize()
    return text


def _extract_booking_id(text: str) -> str:
    match = re.search(r"\bK\d+\b", text, re.IGNORECASE)
    return match.group(0).upper() if match else text


def _extract_class_id(text: str) -> str:
    match = re.search(r"\bC\d+\b", text, re.IGNORECASE)
    return match.group(0).upper() if match else text


class KeywordModel:
    """A stand-in model that decides with keyword rules. It needs no AI."""

    def decide(self, instructions, history, tools):
        """Return a reply or a tool request, based on the last message."""
        last = history[-1]
        if last["role"] == "tool":
            return {"text": last["content"]}

        raw = last["content"]
        text = raw.lower()

        if "move" in text or "switch" in text or "change" in text:
            return {
                "tool": "request_booking_move",
                "arguments": {
                    "booking_id": _extract_booking_id(raw),
                    "new_class_id": _extract_class_id(raw),
                },
            }

        if "booking" in text or "booked" in text:
            return {
                "tool": "look_up_booking",
                "arguments": {"booking_id": _extract_booking_id(raw)},
            }

        if "class" in text or "classes" in text or any(day in text for day in DAYS):
            return {
                "tool": "classes_on",
                "arguments": {"day": _extract_day(raw)},
            }

        if "hello" in text or "hi" in text:
            return {
                "text": "Hello! I can check class schedules, look up a booking, or request a class move."
            }

        return {
            "text": "I'm not sure how to help with that. I can check classes on a day, look up a booking, or request a class move."
        }
