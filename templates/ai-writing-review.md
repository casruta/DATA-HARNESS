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

The scanner targets ordinary Markdown prose and list items. It skips common headings, tables, chart captions, code, quotations, link lists and the final disclosures section. Unusual markup, nested quotations or text in graphics require manual review. Absence of prompts says nothing about authorship.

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
