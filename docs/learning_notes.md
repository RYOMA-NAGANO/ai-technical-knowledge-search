# Learning Notes

Add notes as you work. Use your own words and include real observations from your runs.

## Session: 2026-12-27 — 切块（Chunking）

### 问题 1：长小节的末尾，模型读不到

- **现象：** 16 条配置小节里有 5 条超过 256 个 token：`linger.ms`（3.8 为 268，4.0 为 306）、`acks`（两个版本都是 326）、`batch.size`（4.0 为 308）。把 4.0 `linger.ms` 末尾的 `Default: 5` 改成 `Default: 999`，生成的向量完全没变。
- **原因：** `all-MiniLM-L6-v2` 一次最多读 256 个 token，超出的部分会被忽略，而 `Default:` 在每个小节的末尾附近。
- **解决：** 超过 1200 个字符的小节在句子边界拆成两块，16 条小节变成 21 块，最长的一块是 252 个 token。
- **代价：** 代码按字符数切，模型按 token 数限制，两者不完全对应。以后增加新配置，要重新检查 token 数。

### 问题 2：直接拆开，后半块不知道在说谁

- **现象：** 如果直接把 4.0 `linger.ms` 切成两半，后半块只写 "The default changed from 0 to 5"，看不出是哪个配置。
- **原因：** 每一块单独生成向量，而配置名只出现在小节开头，留在了前半块。
- **解决：** 拆开的每一块开头都重复配置名和默认值，例如 `linger.ms` 和 `Default: 5`。
- **代价：** 有少量重复文字，而且同一个答案可能出现在两块里，标注标准答案时要选定其中一块。

### 我自己的理解

<!-- 用自己的话写：为什么要切块？为什么不直接换一个能读更长的模型？ -->

## Session: YYYY-MM-DD

### What I worked on

<!-- Name one module or concept. -->

### What I expected

<!-- Write your prediction before running the code. -->

### What actually happened

<!-- Include real output or a concise description. Do not invent metrics. -->

### What I learned

<!-- Explain the concept in your own words. -->

### A failure, or test coverage if no failure appeared

<!-- If something failed, record what happened, what you checked, and what you will try next. If no failure appeared, describe what the tests cover and how difficult they are. -->

### Design choice and trade-off

<!-- Explain one choice and one alternative you considered. -->
