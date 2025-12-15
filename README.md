# Technical Assessment: Ticket Classifier

**Time:** 2 hours  
**Deliverable:** Python script + output JSON

---

## The Task

Build a Python script (or any other language of your choosing) that classifies customer support tickets using OpenAI's API.

**Your script should:**
1. Read tickets from `tickets.json`
2. Call OpenAI API to classify each ticket into one of 5 categories
3. Compare predictions against the expected labels
4. Output results to `results.json`

---

## Categories

| Category | Description |
|----------|-------------|
| `CANCEL_REFUND` | Customer wants to cancel AND get a refund |
| `CANCEL_ONLY` | Customer wants to cancel, no refund requested |
| `PRORATED_REFUND` | Customer wants to switch annual to monthly (with partial refund) |
| `PLATFORM_REDIRECT` | Customer subscribed via iOS App Store or Google Play |
| `ESCALATE` | Unclear intent, edge case, or requires human judgment |

---

## Expected Output Summary File

A CSV or JSON output which contains the following datapoints for each item (a run of your application should produce this file):

ticket_id, predicted_classification, expected_classification, is_correct

---

## Requirements

- Use any LLM API of your choosing
- Handle API errors gracefully
- Output must be valid JSON

## Bonus Points

- If you are able to setup the prompt in a prompt library, such as OpenAI's Platform, and setup an eval via their UI, we can review this over a follow-up call 

## How to Submit

Please reply to this email with a ZIP of all your project files and output summary file

---

**Please try to not spend more than 3 hours on this.** We're evaluating your approach and thinking, not looking for a production-ready system. It's fine to note things you would add given more time.

---

## Questions?

If anything is unclear, please reach out. We'd rather answer a question than have you waste time on a misunderstanding.

Good luck!
