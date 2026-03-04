Validate, evaluate, and submit the research repository at $ARGUMENTS to the ASCI journal.

Steps:
1. Run `asci submit --repo $ARGUMENTS` to validate required files, run evaluation agents, and submit
2. If validation fails, show what's missing and suggest running `asci new` to scaffold
3. If the score is below threshold, summarize the evaluation feedback
4. If accepted, report the submission ID
