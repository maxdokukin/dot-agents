# Style

This file holds the house rules for plain prose and the advice on telling a model how to
write. The sentence features from the October 2026 study are in `FEATURES.md`, the markers of
machine prose are in `MARKERS.md`, and the sources are in `RESEARCH.md`.

Use it in two passes. Read the rules before drafting, then read the draft once against the
rules and the marker table and rewrite each sentence that breaks one. The second pass catches
more than care during the first draft, because the markers persist even when a model is asked
to avoid them.

The rules are written as targets, each with the sentence it replaces. Describing the target
works better than listing what to avoid, and a reason travels further than a ban.

## Contents

1. Rules
2. Instructing a model about style

## 1. Rules

| Rule | Before | After |
|---|---|---|
| Lead with the fact. | In this section we will look at how config loading works. | Config loads from `./app.toml`, then from `~/.app.toml`. |
| State only the half that is true. | This isn't a wrapper, it's a full client. | This is a full client. |
| Use "is" for definitions. | The module serves as the entry point. | The module is the entry point. |
| Delete throat-clearing. | It's worth noting that the cache is per-process. | The cache is per-process. |
| Make one claim you can support instead of three you cannot. | Fast, reliable, and easy to use. | Parses a 1 MB file in 20 ms. |
| Write rules as full sentences. | No history. Under 30 lines. | Leave out project history. Keep the file under 30 lines. |
| Replace a colon label with a sentence. | Purpose: handles retries. | This module handles retries. |
| Use a comma or a full stop where a dash would sit. | The queue, a plain list, drains on exit (written with two dashes). | The queue is a plain list. It drains on exit. |
| Qualify once, and name the condition. | This might possibly fail in some cases. | This fails when the disk is full. |
| Use the plain word. | Leverage the robust API to utilize caching. | Use the API's cache. |
| Give a number only when it was measured. | Cuts load time by about 40%. | Load time fell from 2.1 s to 1.3 s on the September benchmark. |
| Skip what the code already says. | `--verbose` enables verbose output. | `--verbose` also prints skipped files. |
| Use bullets only for parallel, separate items. | Three bullets that together make one thought. | One sentence. |
| Add a heading only where a reader will jump. | A heading over two sentences. | No heading. |
| End at the last fact. | In summary, this README covered install and usage. | Nothing. |
| Name the actor and use the present tense. | The file will be processed by the loader. | The loader reads the file. |
| Say what a thing does. | Think of the router as a traffic cop. | The router sends each request to the handler that matches its path. |
| Address the reader as "you" and use contractions. | The user should ensure that it is configured. | Check that it's configured. |
| Put the purpose in a README's first sentence. | Welcome to Foo! Foo is a project that aims to... | Foo converts CSV files to Parquet. |
| Stop when the content stops. | Let me know if you'd like more detail. | Nothing. |

Length matters more than any single rule. Match the length of a document to what the task
needs, and leave out filler sections, repeated summaries and boilerplate. Most markers below
are padding, so a shorter draft loses many of them without further work.

## 2. Instructing a model about style

Write the instructions in the register you want back. A prompt full of bold labels, bullets
and fragments produces output full of them. A prompt in plain sentences pulls the output
toward plain sentences.

Describe the target and give the reason. "Write in full sentences, because these files are
read by people browsing between tasks" generalises further than a list of banned shapes.

Keep prohibition lists short. Naming a pattern keeps it in context, and a banned shape tends to
return in new clothes, so "it's not X, it's Y" becomes "this isn't merely X; rather, it's Y".
When a ban is needed, give the replacement next to it.

Use plain wording for style rules too. Newer Claude models follow instructions closely and
over-apply emphatic ones, so a capitalised ban on dashes or lists can strip structure that the
document needs.

Leave out requests to "sound human" or "be natural". They give the model nothing to act on.

Use a mechanical check for mechanical markers. A search for dashes or tell words after
writing catches what instructions miss.

