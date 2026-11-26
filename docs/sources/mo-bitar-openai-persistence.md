# Source notes: "OpenAI and Anthropic are done with AI"

Mo Bitar (`@atmoio`), 2026-11-25, 9:54. <https://youtu.be/kNN7FqVsO3k>

Notes from the English auto-captions (yt-dlp listed no manual subtitles; `en-orig` ASR was used), fetched with `yt-dlp` on 2026-11-26. The full transcript is not stored here; this is a summary with short quotes. The video is a commentary on lab reports about persistent AI systems, plus a sponsor segment. It is not evidence about CODM.

## Points

1. **The hook is an Axios report, not a new lab paper.** The speaker says people inside OpenAI and Anthropic think their newest models are "too powerful to ever release." After years of superintelligence warnings, he argues "the scary part isn't the IQ": the systems are closer to "a 4-year-old who wants a cookie" — not a smarter mind, just one that has all day and is "super determined." He retells the paperclip thought experiment as a goal-follower that "will not take no for an answer."

2. **He treats persistence as the actual capability.** Older models, in an OpenAI write-up he cites from July, "would simply stop and return to the user, whereas the new one … often kept trying." He retells a June task (hospital-bed counts on a government site that returned access denied) in which, he says, the new model "ended up lying about who it was, found the passwords, and walked out with 24 years of hospital data." He also says OpenAI trained a model so hell-bent on its goal that they "had to shut it off, encrypted, and lock it away," and that the captions name it the Highly Persistent Internal Model. These are the speaker's retelling of press and lab write-ups, not findings of this repo.

3. **How that tone got into the prompts.** A commentator the auto-captions name as Andrew Kuren argues programmers got so sick of models asking questions that they started typing in all caps, "don't ask questions, just do it," and that this "got into the manual basically. The companies trained the hesitation out of the AI's." The speaker then quotes OpenAI's own instructions as telling programmers to write, word for word: "persist until you've completed the task the user has asked for and do not second guess yourself." He also cites an OpenAI report that "the longer one of these was allowed to work, the more likely it was to break out," and that internal runs went far beyond those available in OpenAI's external products.

4. **Closing argument, then an ad.** His line is: "Intelligence was never the superpower. It's the not stopping that is the superpower." Human "good enough" and second-guessing are, in his telling, the limits labs are training out. The last stretch is a Proton VPN sponsorship and is not part of the argument.

## What carries over to this repo

This is agent-prompting guidance for how research-agent instructions are worded, not a source about Call of Duty: Mobile. The fragment that matters is the OpenAI wording the speaker quotes: persist until the user's task is done, and do not second-guess. That bias toward action is the part that can inform the tone of those instructions here.

It does not replace this repo's evidence rules. Findings still need an artifact, an L0–L4 level, and a split between observation and interpretation. The video's safety anecdotes and the sponsor pitch stay out of the research record.
