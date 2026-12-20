# Cold-reader pass (Step 6)

A reader who has only the report finds what the machine audit cannot: an intuition that doesn't land, a term that slipped through without a gloss, a takeaway anyone could have guessed.

## Running it

Spawn it with this session's subagent tool in the same turn as the first `finish_report.py` run. Give it the path to the built HTML and the prompt below — never the paper, the notes, or your own summary. With no subagent tool (e.g. Claude.ai), do the pass yourself against the HTML alone, without looking back at the paper or notes, and set `"reader": "self"`.

Prompt:

> You are a competent engineer who has never worked in this paper's subfield. Read only the HTML report at PATH. Do not look anything up. Then write this JSON to NOTES/cold_reader.json (or return it, if you cannot write files):
>
> ```json
> {"reader": "subagent",
>  "answers": {"problem": "", "method": "", "takeaways_new": ""},
>  "findings": [{"kind": "", "item": ""}]}
> ```
>
> - `answers.problem`: what problem the paper solves and why it was hard, from the "problem, in plain terms" section alone.
> - `answers.method`: the method in three sentences.
> - `answers.takeaways_new`: what the Takeaways section tells you that you could not have guessed from an abstract. If nothing, leave it empty and add an `unanswerable` finding.
> - `findings`: one entry per problem. `kind` is `unexplained_term` (a term used but never explained; `item` = the term), `uncheckable_number` (a number with no way to check it; `item` = the number as written), `unanswerable` (you could not answer one of the three; `item` = `problem`, `method` or `takeaways_new`, and leave that answer empty), or `other`.

## Using the verdict

Save the JSON if the subagent returned it instead of writing it. Fix its findings and the audit's FAILs in one editing pass on `notes/content.html`. Then add a `resolution` to every finding: `"fixed: what you changed"` or `"kept: why it is not a problem"`.

`finish_report.py --final` refuses to pass while the file is missing, any answer is empty without an `unanswerable` finding, any finding has no resolution, or a finding marked `fixed` is still visibly unfixed (the term still in the body with no `#vocab` entry, the number still in the report and absent from `claims.md`).
