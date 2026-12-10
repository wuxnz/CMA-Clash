<!-- SPDX-FileCopyrightText: 2026 CMA Clash contributors -->
<!-- SPDX-License-Identifier: MPL-2.0 -->
Write {count} original {format_label} practice questions for the {certification} exam, topic "{topic}", difficulty {difficulty}.

Rules
- Base every question on the reference sources below and cite the markers you used in "references" (for example ["S1"]). Do not use facts that the sources do not support.
- Exam style: realistic scenario or direct knowledge check; one unambiguous best answer; plausible distractors of similar length; no "all of the above" or "none of the above"; no trick wording.
- Do not copy any existing question verbatim.
- multiple_choice: exactly 4 choices. true_false: choices exactly ["True", "False"]. short_answer: choices empty, correct_answer is a short phrase.
- correct_answer must equal one of the choices exactly (except short_answer).
- incorrect_explanations: one entry per wrong choice, keyed by its letter (A, B, C, D).
- difficulty: beginner, intermediate or advanced.

Return only JSON matching this shape:
{{"questions": [{{"question": "...", "choices": ["...", "...", "...", "..."], "correct_answer": "...", "explanation": "...", "incorrect_explanations": {{"A": "..."}}, "difficulty": "{difficulty}", "references": ["S1"]}}]}}
