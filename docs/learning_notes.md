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
- **Possible improvement:** When one chunk is found, also return the other chunks of the same setting.

### Problem 6: Different wording from the source text lowers the ranking

- **What happened:** For the question about making data smaller, `compression.type` ranked only 4th (0.3094). `buffer.memory` ranked 1st (0.4316).
- **Cause:** The question says "smaller", but the source text says "compression". As a comparison, I changed only "make the data ... smaller" to "compress the data", and `compression.type` moved from 4th to 1st (0.4989).
- **Decision:** I kept the original question, because real users may not know the technical term.
- **Possible improvement:** Compare with another embedding model. Adding keyword search may not help here, because the question does not contain the word "compression".

### Problem 7: Two settings have very similar meanings

- **What happened:** For the question about sending messages in very small groups, `linger.ms` ranked 1st (0.5063) and the expected answer, `batch.size`, ranked 2nd (0.4045).
- **Cause (a guess, not tested yet):** Both settings are about batching. One controls how long to wait, and the other controls how much fits in a batch. Their source texts also mention each other.
- **Decision:** The correct answer is still in the top 5, so I made no change for now.

### Problem 8: Unrelated questions still return results (not solved)

- **What happened:** Asking 4.0 "How do I make a pizza?" still returned 5 Kafka settings. The highest score was only 0.1014.
- **Cause:** Top-K only sorts the results and keeps the first few. It does not check whether the scores are high enough.
- **Possible improvement:** Set a minimum score, but choose it with more test data instead of one or two examples.
