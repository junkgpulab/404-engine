# What is whose

404 Engine is a changed copy of a part of [Scream-P100](https://github.com/Megla123/Scream-P100) (commit `462854e`; since version 1.1.0 with the engine files of commit `d333c57`). Everything below is under the MIT licence unless the table says otherwise.

| Part | Origin | Licence |
|---|---|---|
| `engine-q4e/`: the engine | Q4E by Megla123 and the Scream-P100 contributors, written from scratch by them | MIT, [LICENSE](LICENSE) |
| `engine-q4e/`: pictures, several chats at once, long contexts with their rows in the computer's memory, parked conversations, and how the writing kernels of 404 Engine work together with them | Scream-P100, commit `d333c57` (30 December 2026), by Megla123 and the Scream-P100 contributors | MIT, [LICENSE](LICENSE) |
| `engine-q4e/`: every file or passage marked `404 Engine` in its comments | new or rewritten here: the writing kernels, the early loading of weights, the joint launches, the two-step output head, the choice of the number of guesses | MIT, [LICENSE](LICENSE) |
| `engine-q35/`, `engine-mg/tools/sassfix.py`, `profile/`, `scripts/`, `run.sh`, `docs/Q4E.md` | Scream-P100 | MIT, [LICENSE](LICENSE) |
| `setup.sh` | Scream-P100, limited here to one model and two P100 cards | MIT, [LICENSE](LICENSE) |
| `engine/data/draft_vocab_sl.bin` | Scream-P100, from sFNX's `draft_vocab_en.bin` | MIT, [third_party/sfnx/](third_party/sfnx/) |
| `check.sh`, `profile404.py`, `speedtest.py` | written here | MIT, [LICENSE](LICENSE) |
| `tasks.jsonl` | the first 80 prompts of HumanEval+ (EvalPlus), which extends OpenAI's HumanEval | Apache-2.0 (EvalPlus), MIT (HumanEval) |

Not included: the model files (Unsloth's GGUF of Qwen4-35B-A3B), Strata's server and tools (MIT) and llama.cpp (MIT). `setup.sh` downloads them from their own pages; their licences are theirs.

From Scream-P100's own notice, about Q4E: the thread layout of
q4e's `k_pf_qsa2` (q in registers, 8 heads x 4 dims of sums a thread, the next rows loaded while a step is used) from `k_qsa_attend_c`
in JahadTK's Project Neo (https://github.com/JahadTK/Project-Neo, `attnc.cu`, MIT), the layout only, written anew for q4e's data.
