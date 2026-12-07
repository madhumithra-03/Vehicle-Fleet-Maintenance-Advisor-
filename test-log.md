# Vehicle Fleet Maintenance Advisor - Test Log

## Project Details
- Project Name: AI-39 Vehicle Fleet Maintenance Advisor
- Technology: Python, Streamlit, Pandas and Groq AI
- AI Model: openai/gpt-oss-20b

## Test Cases

| Test No. | Test Description | Expected Result | Actual Result | Status |
|---|---|---|---|---|
| 1 | Vehicle travelled 10,000 km or more | Maintenance due | V002 correctly marked as due (12,566 km travelled) | PASS |
| 2 | Vehicle serviced 180 days or more ago | Maintenance due | V001 correctly marked as due (193 days since service) | PASS |
| 3 | Vehicle below both maintenance limits | Not due | V003 correctly absent from the maintenance due list | PASS |
| 4 | Vehicle exceeds both limits | Maintenance due | V014 correctly marked as due (10,480 km and 204 days) | PASS |
| 5 | Tyre service AI explanation | Correct tyre recommendations | Correct explanation generated | PASS |
| 6 | Brake service AI explanation | Correct brake recommendations | Correct explanation generated | PASS |
| 7 | Oil change AI explanation | Correct oil service recommendations | Correct explanation generated | PASS |
| 8 | General service AI explanation | General inspection recommendations | Correct explanation generated | PASS |
| 9 | Current odometer lower than service odometer | Data validation error | 1 invalid record detected and excluded from calculations | PASS |
| 10 | Missing or invalid service date | Data validation error | 1 invalid record detected and excluded from calculations | PASS |

## Prompt Improvement and Retesting

### Issue Identified
The AI initially mentioned an incorrect maintenance interval of 1,000 km.

### Improvement Made
Updated the AI maintenance prompt to explicitly state that the only maintenance due conditions are:
- Distance travelled reaches 10,000 km.
- Days since last service reaches 180 days.

### Retest Result
The AI correctly explained the maintenance due conditions in subsequent tests.

Status: PASS

## Responsible AI Checks
- Maintenance due decisions are calculated using Python.
- AI does not decide which vehicles are due.
- AI recommendations are based on the supplied service type.
- AI is instructed not to invent mechanical faults.
- Invalid vehicle records are excluded from maintenance calculations.

## Overall Testing Result
- Total test cases: 10
- Passed: 10
- Failed: 0
- Pending: 0

All ten test cases passed during testing.