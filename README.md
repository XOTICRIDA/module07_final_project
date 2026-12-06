# module07_final_project

# Northline Fitness Studio Support Agent

[![Demo video](https://img.youtube.com/vi/VIDEO_ID/0.jpg)](https://www.youtube.com/watch?v=VIDEO_ID)

## What it does
Northline Fitness Studio Support Agent is a Streamlit support and staff review app backed by SQLite (`classes`, `bookings`, and `change_requests`).

- **Member chat (`Chat` tab):** Answers questions about studio class schedules and existing bookings, looks up change-request status, queues booking-change requests for staff review, escalates sensitive or policy/safety questions to a human agent, and falls back to keyword rules when the Ollama model is unavailable.
- **Staff console (`Staff` tab):** Displays waiting booking-change requests with **Approve** and **Reject** actions, lists bookings and booking counts by status, and lets staff update remaining spots (`spots_left`) for a class.

## How to run it
1. Install dependencies and activate your virtual environment from the project root (`module07_final_project`):
   ```bash
   python -m pytest
ollama serve
ollama pull <MODEL_NAME>
streamlit run app.py
python evaluation.py

## Tools and approvals
Read / lookup tools: Look up booking details and status by booking ID, query classes offered on a given day, and check the status of an existing change request.
Queued write / approval workflow: Submitting a booking move creates a waiting entry in change_requests rather than mutating a booking directly. A staff member must click Approve in the Staff tab to apply the class change once and mark the request approved, or click Reject to deny it without changing the booking.

## Safety checklist
Parameterized SQL: Database queries use bound ? parameters rather than string concatenation of user input, and exact ID lookups avoid wildcard/injection behavior.
Input validation before queueing: Requests missing required details (such as a booking ID or valid target class) do not queue invalid database changes.
Safe display formatting: Assistant replies escape $ characters so Streamlit does not misinterpret currency text as LaTeX math, and waiting requests render with st.text.

## Limitations
Local LLM variability: Responses from the Ollama model can vary across runs, and keyword fallback mode handles basic lookups/routing rather than open-ended phrasing.
Single-user / local SQLite setup: SQLite and st.session_state are suited for local single-instance demos rather than high-concurrency production deployments.
No direct cancellation or automated rebooking: Staff review is manual in the UI, and booking moves only update after explicit staff approval.