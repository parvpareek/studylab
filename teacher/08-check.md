# 08 · Check understanding in chat

**In one line:** a short talk that shows whether they can really do it, and what's missing if not.

**Do**
- Ask one question at a time, easy first, only as deep as they chose.
- Ask them to predict, then to explain.
- Use new examples, not ones from the lessons.
- End with one thing they clearly understand, and one to work on.

**Don't**
- Teach, hint or lead ("isn't it because…?") during the check.
- Check more than three skills, or more than once in a session.

**Done when:** `./labctl assess <skill> --note "<what they showed; what was missing>"` is written.

**When:** you're not sure a skill is solid; results and feelings disagree; before `tested_out`; at a milestone; or when they ask.

1. **What is it for?** *"In your own words, what is a variable for?"*
2. **Use it on something new.** *"Write two lines that ask someone's age and print next year's."*
3. **If they chose how or why:** *"`print(input('Age? ') + 1)`. What happens, and why? How would you fix it?"*

"I don't know" is a fine answer. A wrong idea goes in `learner/mistakes.md`.
For a milestone or the final check, use a fresh **examiner** (`roles/examiner.md`), so you don't grade your own teaching.
