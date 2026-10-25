# Debugging Checklist

## Observe

- [ ] Record the reported symptom and its source.
- [ ] Inspect the path from the public interface to the first incorrect state.
- [ ] Mark the result `[UNKNOWN]` if the path cannot be observed.

## Explain

- [ ] Minimize the observed scenario.
- [ ] List plausible causes and the evidence for each.
- [ ] Change one variable at a time during investigation.
- [ ] Record the confirmed cause and affected boundary in `analysis.md`.

## Handoff

- [ ] Name the smallest production change that addresses the cause.
- [ ] Remove temporary logs or list those that remain.
- [ ] Record the behavior the implementer must inspect after the change.

## Root Cause Record

- Symptom:
- Observation and source:
- First incorrect boundary:
- Causes considered:
- Confirmed cause:
- Fix boundary:
- Remaining uncertainty:
