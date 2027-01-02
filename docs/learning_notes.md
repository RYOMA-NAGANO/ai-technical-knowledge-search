# Learning Notes

Add notes as you work. Use your own words and include real observations from your runs.

## Session: 2026-12-27 — Retrieval and Evaluation

### Test Results

10 questions, 5 for each version. The scores come from `python -m src.main --evaluate`. I also entered each question by hand in `python -m src.main`, and the rankings and scores matched.

| | By chunk ID (main score) | By setting name (for reference) |
|---|---|---|
| Hit@1 | 60% (6/10) | 70% (7/10) |
| Hit@5 | 90% (9/10) | 100% (10/10) |

| Version | Question | Expected chunk | Rank |
|---|---|---|---|
| 3.8 | Which producer setting controls how long records may wait to be collected into a batch? | `3.8:linger.ms:2` | **3** |
| 3.8 | How do I limit the memory used to hold messages that have not been sent yet? | `3.8:buffer.memory:1` | 1 |
| 3.8 | How can I make the data my producer sends smaller to save network bandwidth? | `3.8:compression.type:1` | **4** |
| 3.8 | How long does the client wait for the server to reply before it tries again? | `3.8:request.timeout.ms:1` | 1 |
| 3.8 | what is default value of linger.ms | `3.8:linger.ms:2` | 1 |
| 4.0 | Which producer setting controls how many times a request may be retried after a temporary error? | `4.0:retries:1` | 1 |
| 4.0 | what is default value of linger.ms | `4.0:linger.ms:2` | 1 |
| 4.0 | i want to make sure the message won't lose, all messages confirmed to be received. | `4.0:acks:2` | **6** |
| 4.0 | What is the longest total time before I know whether a message was sent successfully, including retries? | `4.0:delivery.timeout.ms:1` | 1 |
| 4.0 | Can sending messages in very small groups slow down my producer? | `4.0:batch.size:1` | **2** |

Unavailable version: searching `9.9` returned no results and did not use another version instead.

**What these scores do not prove:** There are only 10 questions, so one miss changes a score by 10 points. Each version has only 10 or 11 chunks, so picking 5 at random would include the right one almost half the time. This makes Hit@1 more convincing than Hit@5. Most questions were written with AI help while looking at the source text, so their wording may be close to the original.

### Problem 1: The model cannot read the end of long sections

- **What happened:** 5 of the 16 configuration sections were longer than 256 tokens: `linger.ms` (268 in 3.8, 306 in 4.0), `acks` (326 in both versions), and `batch.size` (308 in 4.0). I changed `Default: 5` to `Default: 999` at the end of the 4.0 `linger.ms` section, and the vector did not change at all.
- **Cause:** `all-MiniLM-L6-v2` reads at most 256 tokens at a time and ignores the rest. `Default:` is near the end of each section.
- **Solution:** Sections longer than 1,200 characters are split into two chunks at a sentence boundary. The 16 sections became 21 chunks, and the longest one has 252 tokens.
- **Trade-off:** The code splits by characters, but the model's limit is in tokens, and the two do not match exactly. Token counts must be checked again when new settings are added.

### Problem 2: After a simple split, the second half does not say which setting it describes

- **What happened:** If the 4.0 `linger.ms` section is simply cut in half, the second half only says "The default changed from 0 to 5", without naming the setting.
- **Cause:** Each chunk gets its own vector, but the setting name appears only at the start of the section, so it stays in the first half.
- **Solution:** Every split chunk starts with the setting name and default value, for example `linger.ms` and `Default: 5`.
- **Trade-off:** Some text is repeated, and the same answer can appear in two chunks, so one of them must be chosen as the expected answer.

### Problem 3: Without a version filter, search can return the wrong version

- **What happened:** In demo 3, I chose 4.0 and asked for the default value of `linger.ms`. Before filtering, 3.8 ranked first (0.5872, default 0), ahead of 4.0 (0.5842, default 5).
- **Cause:** The question did not mention a version, and the text for the two versions is very similar. In the real corpus, 6 of the 8 settings have exactly the same text in both versions, so similarity alone cannot tell them apart.
- **Solution:** Filter by version first, then calculate similarity and rank. The same question, "what is default value of linger.ms", now finds the matching chunk for both 3.8 and 4.0.
- **Trade-off:** The user must choose a version first, and cannot compare versions in one search yet.

### Problem 4: Two chunks look correct, but only one can be the expected answer

- **What happened:** For the 3.8 question about how long records may wait to be batched, the expected answer was originally `3.8:linger.ms:1`. After checking the source text, I changed it to `3.8:linger.ms:2`. Hit@1 by chunk ID dropped from 70% to 60%.
- **Cause:** `linger.ms` is split into two chunks, and both mention the waiting time. Chunk 2 says "This setting gives the upper bound on the delay for batching", which answers "how long" more directly.
- **Solution:** Choose the chunk with the most direct evidence in the source text, whether the score goes up or down. I also calculate a score by setting name, to separate "wrong setting" from "right setting, wrong chunk".
- **Trade-off:** The main score is strict. Another chunk of the same setting counts as a miss even if it is useful.

### Problem 5: The right setting was found, but not the chunk with the key evidence

- **What happened:** For the question about not losing messages, `4.0:acks:1` ranked 2nd, but the expected chunk `4.0:acks:2` ranked 6th, outside the top 5.
- **Cause:** `acks` is split into two chunks, and the guarantee that "the record will not be lost" is in chunk 2. The question also did not mention replicas. When I asked "How do I make sure a message is not lost and all replicas confirm they received it?" instead, `4.0:acks:2` ranked 1st (0.3447).
- **Decision:** I kept the original question and did not change it to improve the score.
- **Solution (added 2026-12-31):** When any chunk of a setting is found, `src/sections.py` shows the full official section. The labeled evidence is now shown for 10 of the 10 golden questions, up from 9. Hit@5 by chunk ID is still 90%, because it measures search before this step.

### Problem 6: Different wording from the source text lowers the ranking

- **What happened:** For the question about making data smaller, `compression.type` ranked only 4th (0.3094). `buffer.memory` ranked 1st (0.4316).
- **Cause:** The question says "smaller", but the source text says "compression". As a comparison, I changed only "make the data ... smaller" to "compress the data", and `compression.type` moved from 4th to 1st (0.4989).
- **Decision:** I kept the original question, because real users may not know the technical term.
- **Possible improvement:** Compare with another embedding model. Adding keyword search may not help here, because the question does not contain the word "compression".

### Problem 7: Two settings have very similar meanings

- **What happened:** For the question about sending messages in very small groups, `linger.ms` ranked 1st (0.5063) and the expected answer, `batch.size`, ranked 2nd (0.4045).
- **Cause (a guess, not tested yet):** Both settings are about batching. One controls how long to wait, and the other controls how much fits in a batch. Their source texts also mention each other.
- **Decision:** The correct answer is still in the top 5, so I made no change for now.

### Problem 8: Questions without an answer still return results (partly solved)


- **What happened:** Asking 4.0 "How do I make a pizza?" still returned 5 Kafka settings. The highest score was only 0.1014.
- **Cause:** Similarity shows whether a passage looks like the question, not whether it contains the answer. Top-K only sorts the results, so there is always a first result.

**Step 1: Check whether a minimum score is enough**

I compared the top score of the 10 golden questions with 8 questions the data cannot answer.

| Question (4.0) | Top score | First result |
|---|---|---|
| How do I make a pizza? | 0.101 | `compression.type` |
| Golden question about not losing messages (answerable) | 0.362 | `delivery.timeout.ms` |
| What is the default value of max.block.ms? | 0.491 | `buffer.memory` |
| What is the default value of session.timeout.ms? | 0.534 | `delivery.timeout.ms` |

Two questions without an answer scored higher than a question with an answer. No single minimum score can separate the two groups:

- A minimum of 0.35 kept all 10 golden questions, but let these two through.
- A minimum of 0.54 blocked all 8, but also rejected 6 of the 10 golden questions.

**Step 2: Choose the minimum score**

I tested 38 questions the data can answer (including the golden set) and 24 questions that are not about Kafka.

| Type | Questions | Top score range |
|---|---|---|
| Answerable | 38 | 0.251 to 0.667 |
| Not about Kafka | 24 | -0.001 to 0.479 |

| Minimum score | Answerable rejected (38) | Unrelated blocked (24) |
|---|---|---|
| 0.10 | 0 | 13 |
| 0.15 | 0 | 18 |
| 0.18 | 0 | 20 |
| **0.20** | **0** | **21** |
| 0.25 | 0 | 22 |
| 0.26 | 2 | 22 |
| 0.30 | 4 | 22 |
| 0.35 | 6 | 22 |

**Decision: 0.20.** The rule is to never reject an answerable question first, then block as many unrelated ones as possible.

- **Result:** 0.20 rejected 0 of 38 answerable questions and blocked 21 of 24 unrelated ones.
- **Why not higher:** From 0.26, answerable questions are rejected. 0.35 kept the whole golden set in Step 1, but rejects 6 of these 38 questions.
- **Why not 0.25:** It blocks one more unrelated question, but the lowest answerable score is 0.2512, only about 0.001 above it. A small change in wording could cause a wrong rejection. 0.20 leaves a margin of about 0.05.
- **Why not lower:** 0.15 blocks only 18 unrelated questions and does not save any answerable one.
- **Limit:** 0.20 is a safe choice, not a proven best value. Some of these questions were also used to choose it, so this is not an independent test.
- **Where:** The check is in `search()`, not in `retrieve()`. `evaluate()` also calls `retrieve()`, so filtering there would mix the minimum score into Hit@K. Hit@1 and Hit@5 did not change.

**Step 3: Check the setting name**

The minimum score cannot catch `session.timeout.ms` or `max.block.ms`, so `src/setting_names.py` finds setting names in the question and looks for them in the chosen version.

| Result | Example (4.0) | What the program does |
|---|---|---|
| Has its own section | `LINGER_MS_CONFIG`, read as `linger.ms` | Shows results normally |
| Only mentioned in another section | `max.block.ms`, `enable.idempotence` | Says that other sections only mention it |
| Not in the data | `session.timeout.ms` | Says that it does not appear in the data |

- **Decision:** This check only gives a hint and never blocks results, because a word such as `node.js` also looks like a setting name.
- **Tests:** `tests/test_setting_names.py` checks the spellings, the three results, and that `timeout.ms` does not match `request.timeout.ms`.

**What is still not solved**

- Most of these questions were written by AI. 0.20 still needs a test with questions from real users, and must be measured again if the model or the chunks change.
- Some unrelated questions still pass, such as setting an HTTP timeout in JavaScript (0.479), because they share words with Kafka settings.
- Only the first result is checked, so later results can still be unrelated. I tested a minimum of 0.20 for every result, but it hid the correct setting for 2 of the 38 answerable questions, so I did not use it.
- Questions that use a concept instead of a setting name, such as SSL, get no hint.
- The program knows that `max.block.ms` is mentioned, but not that its default value is missing. Something has to read the passage to decide this, so I plan to handle it in the LLM step.

**All test questions and scores**

There are 73 questions. Each score is the top score for that question. Questions without a version were tested on 4.0.

<details>
<summary>Show all questions</summary>

Answerable: 38

| Top score | First result | Question |
|---|---|---|
| 0.667 | `delivery.timeout.ms` | How long until a send is reported as failed? |
| 0.634 | `compression.type` | Is anything compressed by default? |
| 0.616 | `retries` | [4.0] Which producer setting controls how many times a request may be retried after a temporary error? |
| 0.608 | `linger.ms` | [3.8] Which producer setting controls how long records may wait to be collected into a batch? |
| 0.606 | `batch.size` | How big can one batch get? |
| 0.583 | `batch.size` | Do big batches waste memory? |
| 0.576 | `buffer.memory` | Does the producer use exactly the memory I give it? |
| 0.573 | `request.timeout.ms` | [3.8] How long does the client wait for the server to reply before it tries again? |
| 0.562 | `buffer.memory` | What happens when the producer runs out of memory? |
| 0.545 | `linger.ms` | [3.8] what is default value of linger.ms |
| 0.543 | `delivery.timeout.ms` | How many times will it try again if sending fails? |
| 0.529 | `compression.type` | Can I use gzip or zstd? |
| 0.524 | `linger.ms` | Does waiting longer before sending help with throughput? |
| 0.509 | `linger.ms` | [4.0] what is default value of linger.ms |
| 0.506 | `linger.ms` | [4.0] Can sending messages in very small groups slow down my producer? |
| 0.499 | `delivery.timeout.ms` | [4.0] What is the longest total time before I know whether a message was sent successfully, including retries? |
| 0.489 | `retries` | Could a retry mess up the order of my records? |
| 0.486 | `acks` | Will the leader wait for the followers? |
| 0.479 | `compression.type` | Does batching make compression work better? |
| 0.459 | `linger.ms` | Should I add a small delay to improve throughput? |
| 0.442 | `batch.size` | What if a batch never fills up? |
| 0.432 | `buffer.memory` | [3.8] How can I make the data my producer sends smaller to save network bandwidth? |
| 0.422 | `buffer.memory` | [3.8] How do I limit the memory used to hold messages that have not been sent yet? |
| 0.400 | `acks` | What do I lose if only the leader confirms? |
| 0.392 | `request.timeout.ms` | How long do we wait for a reply? |
| 0.389 | `batch.size` | Can I turn off batching? |
| 0.386 | `delivery.timeout.ms` | Can I send without waiting for any confirmation? |
| 0.384 | `retries` | Should I change the number of retries myself? |
| 0.381 | `acks` | What happens if the broker never answers? |
| 0.365 | `compression.type` | Which codecs are supported for shrinking messages? |
| 0.362 | `delivery.timeout.ms` | [4.0] i want to make sure the message won't lose, all messages confirmed to be received. |
| 0.354 | `request.timeout.ms` | Is it safe to not wait for replicas? |
| 0.327 | `delivery.timeout.ms` | My sends are blocking, why? |
| 0.317 | `acks` | When does the producer give up? |
| 0.299 | `delivery.timeout.ms` | Why might my messages arrive out of order? |
| 0.296 | `compression.type` | What's the safest option so I don't lose data? |
| 0.255 | `retries` | What could cause duplicate messages? |
| 0.251 | `delivery.timeout.ms` | My app is running out of space for unsent messages, what should I change? |

Not about Kafka: 24

| Top score | First result | Question |
|---|---|---|
| 0.479 | `request.timeout.ms` | How do I set a timeout for an HTTP request in JavaScript? |
| 0.378 | `buffer.memory` | How much memory does my laptop need? |
| 0.249 | `delivery.timeout.ms` | How do I send a large package by mail? |
| 0.186 | `request.timeout.ms` | How long should I boil an egg? |
| 0.173 | `delivery.timeout.ms` | How long is the flight to Tokyo? |
| 0.163 | `batch.size` | How do I reduce the size of a photo? |
| 0.138 | `request.timeout.ms` | How many lives do I get in this game? |
| 0.123 | `compression.type` | What will the weather be tomorrow? |
| 0.115 | `batch.size` | When does the next train to Kyoto leave? |
| 0.113 | `compression.type` | What is a good pasta recipe? |
| 0.101 | `compression.type` | How do I make a pizza? |
| 0.091 | `compression.type` | How do I fix a flat tire? |
| 0.087 | `acks` | How do I reset my email password? |
| 0.083 | `acks` | How do I reverse a list in Python? |
| 0.079 | `buffer.memory` | How do I book a hotel? |
| 0.076 | `buffer.memory` | Why is the sky blue? |
| 0.073 | `linger.ms` | How can I learn Spanish quickly? |
| 0.056 | `acks` | Who won the football match? |
| 0.040 | `acks` | How do I center a div in CSS? |
| 0.027 | `buffer.memory` | How do I write a SQL join? |
| 0.012 | `batch.size` | How much does a gym cost? |
| 0.005 | `compression.type` | What is the best way to learn guitar? |
| 0.003 | `compression.type` | What is the capital of France? |
| -0.001 | `request.timeout.ms` | How do I install Docker? |

About Kafka, but the answer is not in the data: 11

| Top score | First result | Question |
|---|---|---|
| 0.534 | `delivery.timeout.ms` | What is the default value of session.timeout.ms? |
| 0.491 | `buffer.memory` | What is the default value of max.block.ms? |
| 0.398 | `buffer.memory` | What is the default of max.poll.records? |
| 0.369 | `buffer.memory` | How do I use transactions in the producer? |
| 0.343 | `batch.size` | What is the default number of partitions for a topic? |
| 0.331 | `acks` | What does enable.idempotence do? |
| 0.326 | `acks` | How do I enable idempotence in the producer? |
| 0.317 | `linger.ms` | How do I configure SSL for Kafka? |
| 0.244 | `acks` | How do I set the consumer group id? |
| 0.187 | `request.timeout.ms` | What is bootstrap.servers? |
| -0.002 | `compression.type` | How do I create a topic? |

</details>

## Session: 2027-01-01 — Evidence IDs and Citation Checks

This is the first step of phase 2. `src/evidence.py` prepares for LLM answers and checks them. The code was written with AI assistance and first tested with handwritten answers. The next session connects a real LLM.

| Function | When it will run | What it does |
|---|---|---|
| `build_evidence` | After retrieval, before the LLM | Numbers the retrieved chunks `S1`, `S2`, ... in rank order, and keeps each chunk's ID, version, text, and source URL |
| `check_citations` | After the LLM answers | Returns a list of citation problems. An empty list means none were found |

The LLM will only write `[S1]`. The program looks up the real source URL, so the link does not depend on the LLM.

For "what is default value of linger.ms", 4.0 gave 5 pieces of evidence, and `S1` was `4.0:linger.ms:2`. Version 9.9 gave none, so the program will be able to refuse before calling the LLM.

### Problem 9: A correct refusal looks like a missing citation

- **What happened:** An answer without a citation should be reported. But when the LLM correctly says the evidence is not enough, that reply has no citation either.
- **Options:** Look for words such as "I don't know", or make the LLM reply with a fixed marker.
- **Decision:** I chose a fixed marker, `INSUFFICIENT_EVIDENCE`. Searching for words can miss some refusals, or treat a normal answer as a refusal.
- **Trade-off:** It only works if the LLM follows the instruction, so the prompt must state it clearly.

### Problem 10: An answer can refuse and answer at the same time

- **What happened:** I expected `INSUFFICIENT_EVIDENCE. The default is 5 [S1].` to count as a refusal. In the first version of the code, it passed as a normal answer.
- **Cause:** The code used `==`, which compares the whole answer with the marker. The extra text made them different, so the code went on to check `[S1]`, which was valid.
- **Solution:** If the marker appears together with other text, the answer is reported as invalid. The code checks for an exact refusal first, so a correct refusal still passes.

### Problem 11: A real citation does not prove the claim

- **What happened:** If `S1` says `Default: 5` and the answer says "The default is 0 [S1]", the check finds no problem.
- **Cause:** The code checks that the ID was supplied and that its version is correct. It does not understand what the passage says.
- **Decision:** I kept this as a known limit, and a test in `tests/test_evidence.py` records it. Whether a passage supports the claim must be checked by hand against the source text during evaluation.

What the program does when a problem is found is decided in Problem 13.

## Session: 2027-01-01 — Connecting a Local LLM

`src/generation.py` sends the question and the numbered passages to a local LLM, then returns one of four statuses: `answered`, `refused`, `invalid`, or `error`. `python -m src.main --ask` runs the whole flow. The code was written with AI assistance.

**Settings:** Ollama 0.40.26, `qwen3:8b` (ID `500a1f067a9f`, 5.2 GB), temperature 0, context limit 8192 tokens, thinking off. Each question below was run only once or twice, so these are observations, not scores.

### Problem 12: The LLM gave a wrong answer with confidence

- **What I predicted:** Without any passages, the model would answer 5 and sound sure.
- **What happened:** I asked "What is the default value of linger.ms in Kafka 4.0?" It sounded sure, but answered **1 ms**. The official value is 5. It also said the value was not changed in 4.0, but the source text says it changed from 0 to 5.
- **What surprised me:** While thinking, it wrote "I'm not sure" several times. The final answer did not mention any doubt. A confident tone does not mean the answer is correct.

The same question with different conditions:

| Conditions | Version | Answer |
|---|---|---|
| No passages, thinking on, default settings | 4.0 | 1 ms (wrong) |
| No passages, thinking off, temperature 0 | 4.0 | 5 ms, but it wrongly said the default had not changed |
| With passages | 4.0 | `5 [S1][S2]` |
| With passages | 3.8 | `0 [S1][S2]` |

The first two rows used different settings, so they are not a controlled comparison. Experiment E1 still needs to be run properly.

### Decision: Why I do not use the newest paid model

- **My first thought:** A modern model answered this question correctly, so I thought the small model was not smart enough and that I needed a paid API key.
- **Why I changed my mind:** With the official passages, the same small model answered both versions correctly. The problem was missing knowledge, not reading ability. It is like an open-book exam: the model only needs to read the passage, not remember it.
- **Possible causes of the wrong answer (not confirmed):** Kafka 4.0 may be too new for its training data, and a small model remembers fewer details. The modern model may also have searched the web. I did not check this.
- **A newer model still needs RAG:** Its answer has no source to check, and it cannot know about versions released after its training or private documents.
- **Other reasons:** This is a learning project, and a local model is free. I can repeat experiments without cost, and a reviewer does not need an API key. My computer can run it (RTX 5070 Ti laptop GPU, 12 GB).
- **Trade-off:** A small model may follow instructions less reliably, and a reviewer needs Ollama and a computer that can run the model.
- **When I would change it:** If tests show that it often misreads the passages, breaks the citation format, or cannot call tools reliably. Then I must run all comparison experiments again with the new model.

### Problem 13: The mixed refusal from Problem 10 really happened

- **What happened:** For "What is the default value of max.block.ms?" (4.0), the model explained that the passages do not mention it, then added `INSUFFICIENT_EVIDENCE`. The instructions say to reply with the marker and nothing else.
- **Options:** Report it as invalid, ask the model again, or treat it as a refusal.
- **Decision:** I report it as `invalid`. It is the simplest choice, and it lets me count how often the model breaks the rules.
- **Trade-off:** The model understood that the evidence was missing, but the user does not get a clean refusal. In one test with thinking on, it replied correctly. I have not tested enough to say that thinking fixes it.

### Problem 14: The citation was valid, but the passage did not support the claim

- **What happened:** For the question about not losing messages (4.0), the answer said to use `acks=all` because the followers also acknowledge the record, and cited `[S2]`. The program returned `answered` with no problems.
- **Why it is wrong:** `S2` was `4.0:acks:1`. It says the default is `all` and explains `acks=0` and `acks=1`, but not what `acks=all` does. That explanation is in `4.0:acks:2`, which ranked 6th and was not given to the model. The model probably used its own memory.
- **What was missing:** The answer did not say that the record is safe only "as long as at least one in-sync replica remains alive".
- **What it shows:** This connects Problem 5 (key evidence outside the top 5) and Problem 11 (a real citation does not prove the claim). A mostly correct answer can still be unsupported and incomplete.
- **Next test:** Give the model the full sections from `src/sections.py` and compare the two answers. This is experiment E2.

### Debug mode: see which step caused a bad answer

`python -m src.main --ask --debug` shows the retrieved chunks with scores, the exact LLM input, the raw reply, the cited IDs, and the time for retrieval and the LLM. It also saves each question to `data/processed/traces.jsonl`, which is not stored in Git.

- **Why I need it:** `[answered]` only means that the citation IDs exist and the version is correct. Official documents make an answer possible to check, but the model can still miss a passage, misread it, or add something from its own memory.
- **What it showed:** For the question in Problem 14, `4.0:acks:2` was not in the five chunks sent to the model. The problem started in retrieval, before the model wrote anything.

### Problem 15: The wording of the question changed the evidence and the answer

- **What I predicted:** For "Can I lose data with acks=1?" (4.0), `4.0:acks:2` would not be in the top 5, and the source text would not support the answer.
- **What happened:** Both predictions were wrong. `4.0:acks:2` ranked 2nd (0.3822). The model answered that data can be lost if the leader fails before the followers have copied the record, and the cited passage says this.

| Question (4.0) | Rank of `acks:2` | Answer |
|---|---|---|
| i want to make sure the message won't lose, all messages confirmed to be received. | 6, not sent to the model | Partly unsupported, and a condition was missing |
| Can I lose data with acks=1? | 2, sent to the model | Correct and supported |

- **Possible cause (not tested):** The second question contains the name `acks`. Every split chunk repeats its setting name (Problem 2), so `acks:2` also contains it.
- **What it shows:** The model and the program were the same. Only the question and the retrieved passages changed. Users may not know the setting name, so the first kind of question still matters. Experiment E3 will test different wordings of the same question.

### Problem 16: A split chunk can be misleading on its own

- **What happened:** `4.0:acks:2` starts with "In this case should the leader fail immediately after acknowledging the record...". "This case" means `acks=1`, but that sentence is at the end of `4.0:acks:1`.
- **Why it matters:** The top of `acks:2` says `Default: all`, so a reader who sees only this chunk could think the record is lost with `acks=all`. That is the opposite of the real meaning.
- **In this test:** The model received both chunks and understood them correctly, but it cited only `[S2]`. Citing `[S1][S2]` would be more complete, because `S2` alone does not say which case it describes.
- **Next test (E2):** Send the full section instead of separate chunks, and compare the answers, context size, and time.
