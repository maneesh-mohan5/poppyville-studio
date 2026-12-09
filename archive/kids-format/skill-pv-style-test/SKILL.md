---
name: pv-style-test
description: Help the owner choose Poppyville's art style by generating one character in several styles with free tools. Use for "which style", "try different looks", "style test", "make the character sheets".
---

# pv-style-test

1. `python -m poppyville style-prompts --character sophie` (any character id).
2. Give the owner the sheet path `docs/style-exploration/<id>-styles.md`. They paste the prompts into a free image
   tool whose terms allow commercial use (check the terms first and write them down).
3. When the owner sends the images back, compare them on: same face and outfit as the bible, readable silhouette at
   phone size, how easy it is to animate for free (flat, paper cut-out and storybook are easiest).
4. The brief locks a polished 3D cartoon look. Changing it needs the owner's explicit approval; record the decision
   in `reports/`.
5. After a style is chosen, make reference sheets (front, three-quarter, side, back, expressions) for all seven
   characters in that style, saved to the paths in `bible/character-bible.json` `reference_assets`.
