# Reviewing AI assistance in a draft

Start with the author's account, original notes and revision history. Record which parts involved research, drafting, editing, translation or verification. A detector cannot determine any of that from wording alone. Keep the disclosure accurate even when a classifier favours the human class. Leave the author's label alone when evidence is missing.

## Editorial checks

From the harness root, run the [draft checker](../tools/check_ai_writing.py) on each Markdown edition. In an adopting project, substitute the path to its copy of the tools.

```sh
python -B tools/check_ai_writing.py --language en draft.md
python -B tools/check_ai_writing.py --language fr brouillon.md --json
```

The routine editorial check also prints these prompts. It works without downloads. Each prompt points to source paragraph starting lines. Results contain no excerpts. The JSON output includes a draft hash for checking whether the review still applies.

| Prompt | What to check |
| --- | --- |
| Assistant reply | Did a response to the editor end up in the article? Preserve intentional quotations. |
| Citation placeholder | Open the primary record and replace a broken marker with a working citation. Correct or remove unsupported claims. |
| Generic lead | Can the author start with the specific finding or actor? |
| Repeated opening | Three or more blocks start with the same five words. Keep deliberate repetition when it clarifies comparisons. |

The scanner targets ordinary Markdown prose and list items, including an unheaded disclosure note. It skips common headings, tables, chart captions, code, quotations, link lists and older reports’ separate disclosures sections. Unusual markup, nested quotations or text in graphics require manual review. Absence of prompts says nothing about authorship.

## Reading the style report

The checker asks editorial questions in English and French. Each flag identifies the Markdown lines where the relevant paragraphs start. Read the passage aloud before deciding what to change. A technical term often deserves repetition. Preserve the author’s first person when it identifies who did the analysis.

| Signal | When the checker prompts | Editorial question |
| --- | --- | --- |
| Sentence openings | Three consecutive sentences of at least five words share their first three words. | Does the repetition make a sequence clearer? |
| Sentence patterns | Three sentences in a row share a recognized form, such as “I counted”, “I compared”, “I checked”. | Could the reader follow the method more easily if a sentence led with the result? |
| Generic transitions and balanced constructions | At least three of six consecutive sentences use transitions such as “Moreover” or parallel contrasts such as “not only … but also”. The checks count the two categories separately. | What connects these claims? Does the evidence justify the contrast? |
| Recurring phrases | A seven-word lowercase sequence recurs inside three or more paragraphs. | Is it a necessary technical term or a repeated explanation? |
| Abstract claims | A phrase such as “these findings demonstrate” occurs in a paragraph without a recognized number, attribution or source link. | What observation supports the inference? Check neighbouring evidence too. |
| Uniform lengths | Five sentences of at least eight words differ by at most two words, or four paragraphs of at least 30 words share a sentence count and differ by at most six words. | Does the rhythm obscure a change in emphasis? |

These local checks use the existing Markdown reader and Python’s standard library. They approximate sentence breaks and recognize selected patterns. They can miss paraphrases, cross a section break, mistake a year for evidence or flag deliberate parallelism. Use the [semantic review](../SEMANTIC_REVIEW.md) to verify an argument.

The JSON report includes mean sentence and paragraph lengths, the standard deviation of sentence length in words, and the average percentage of distinct words across sliding 50-word windows. Shorter texts omit that last metric. It also reports percentages of sentences with first-person markers or generic transitions and paragraphs with possible evidence markers. These are descriptive measurements. They cannot establish whether evidence is correct or identify the writer.

## Personal writing profile

Use independently written samples of similar genre in their original language. Keep English and French separate. Leave out translations, co-written work, AI-assisted drafts, quotations and the target of the review. Confirm authorship from the writing history. The tool cannot verify it for you.

    python -B tools/build_style_profile.py --language en --confirm-independent --output .ai-review/profiles/en.json essay1.md essay2.md essay3.md
    python -B tools/check_ai_writing.py --language en --profile .ai-review/profiles/en.json draft.md --json

Keep samples and profiles private and outside version control. The builder refuses to overwrite an existing profile. It stores hashes of normalized prose and measurements, without sample text or filenames. For each language use at least three distinct documents with at least 200 eligible words, eight sentences and three paragraphs each. These are practical minimums for a comparison. Reliability depends on the samples.

The tool reports the median and observed range for each metric. It prompts only beyond that range plus a tolerance of four words for sentence length, three for its standard deviation, 15 for paragraph length, eight percentage points for vocabulary or transitions, 12 for first person and 20 for evidence markers. These are editorial defaults, without statistical calibration. There is no target score. The checker skips comparisons for short drafts and exact reference samples. Without a profile, ordinary prompts still work.

## Optional Pangram comparison

The checker makes no requests to Pangram. A local export contains the eligible prose in plain text. Keep that file private. Sending it to a service is a separate decision that may incur charges. The ordinary check and local classifiers require no export.

    python -B tools/check_ai_writing.py --language en --export-prose .ai-review/draft.txt draft.md
    python -B tools/check_ai_writing.py --language en --pangram-result .ai-review/result.json draft.md --json

For the second command, supply the completed [Pangram 4 API task response](https://docs.pangram.com/api-reference/ai-detection) for the exported prose. A screenshot, dashboard summary or percentage alone cannot identify the passages. The importer checks the text, accepting differences in whitespace between words. It validates each window against the provider’s returned text, then maps the window to paragraph lines. It rejects stale text, failed tasks and malformed offsets. Overlapping windows may refer to the same line. Keep the original response private because it contains the submitted text. The review displays only the version, lines, labels and confidence categories.

## Optional local classifiers

Use these experimental tools to choose passages for a second reading. Both run on the CPU. The [English TMR model](https://huggingface.co/onnx-community/tmr-ai-text-detector-ONNX) uses a quantized RoBERTa classifier. The [French detector](https://huggingface.co/alexis974/detecteur-ia-fr) uses a quantized mmBERT classifier. Neither has an established error rate for this publication. Translation, editing, technical language and passage boundaries can change a classification. Do not compare scores between models or combine them into an article score.

Use Python 3.11 or 3.12. Setup contacts the package index and Hugging Face for dependencies and roughly 530 MB of model assets. The [loader](../tools/ai_detectors.py) pins revisions and verifies SHA-256 hashes before loading either file. Setup accepts no draft. Scanning reads locally cached files without sending the draft anywhere. To change the cache location, pass the same `--cache PATH` for setup and scanning.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install --only-binary=:all: -r tools/ai-requirements.txt
python -B tools/check_ai_writing.py --prepare --language en
python -B tools/check_ai_writing.py --prepare --language fr
python -B tools/check_ai_writing.py --models --language en draft.md --json
python -B tools/check_ai_writing.py --models --language fr brouillon.md --json
```

The checker divides the remaining prose into balanced segments of at most 512 tokens including special tokens. Adjacent windows may share a paragraph line number. The model sees different words in each. The tool skips drafts below 128 content tokens as a practical minimum. That cutoff does not guarantee reliability.

- `not_requested` means the editor ran only the writing checks. `insufficient_text` means the detector skipped the draft. Missing or damaged model files raise an error.
- `scanned` includes each window's source line range, token count and raw `ai_minus_human` margin. A positive margin means the model gave its AI class the larger output. A negative value favours its human class. Neither sign proves authorship. The magnitude does not measure the fraction of generated text.
- Read the surrounding paragraphs. Verify quotations, named actors, sources and the author's intended meaning. Never rewrite to chase a score, change a byline, make an accusation or block a release on this evidence.

## Review record

Record the edition, input hash, author's disclosure, model and revision if used, lines inspected, evidence checked, any concrete corrections and unresolved questions. Keep prompts and draft history private. Before treating a model as a default, test it on held-out writing with documented origins in each language and genre. Include human, generated, translated and mixed drafts. Report missed detections and false alarms separately, including how often an edited or translated passage changes the result. Follow the [benchmark plan](../benchmarks/README.md).
