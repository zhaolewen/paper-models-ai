# Rules for the paper models

These rules apply to every model in this folder, for children and for adults.
Claude Code reads this file automatically when it works in this project.

Before designing or changing a model, also read [LESSONS-LEARNED.md](LESSONS-LEARNED.md): feedback from real builds. When there is new feedback, add it there.

## 1. Build with the printed paper

- The printed paper is the building material. Prefer it for everything, including stands, axles, masts and supports.
- Also allowed, when paper can't do the job: **string**, **toothpicks** and **modelling clay** (for example as a weight in the nose of a glider).
- Avoid everything else in the model: wooden sticks or skewers, metal wire, split pins, coins, cardboard and so on.
- To make a part stronger, use the same paper: fold it, roll it into a tube, make a box shape, or glue several layers together.
- Glue and tools (scissors, ruler, craft knife) are fine. They are not building materials.
- If a model really can't work without something else, say so and agree on it before designing the model around it.

## 2. One type of paper per model

- Each model uses a single type of paper for all its parts.
- Use ordinary printing paper that comes in A4, from **80 g** upwards. Choose the lightest weight that works well for the model.
- The instructions page of each model names the preferred paper, with one clear weight. For example: "Paper: A4 printing paper, 160 g, for all pages."

## 3. Draw every part as many times as it is needed

- If a part is needed more than once, draw it that exact number of times on the pages.
- Never write "needed 4 times", "cut 2x" or "print this page twice". Printing every page once must give all the parts.
- This includes the layers of a part that is made stronger by gluing copies together.

## 4. Use the paper well

- When all the parts are designed, do a last layout step: move the parts forward to fill gaps on earlier pages, turn them if that helps, and drop pages that become empty.
- Avoid large blank spaces, but keep enough room between parts to cut them out easily, and keep the labels readable.
- Keep parts that belong together on the same or neighbouring pages when it costs no extra paper.

## 5. Levels and files

- Simple models go in `for-children/`, complex ones in `for-adults/`. Each model has its own folder. Masks go in `for-children/masks/`: little folding and gluing, the design is what counts.
- Every model comes as a coloured PDF and a to-colour-in PDF, both for A4, plus PNG images of the pages. The scripts make the PNG images; git keeps only the small `cover.png` of each model.
- Give a model a neutral name of its own, never the name of a real brand, product or character: in the title, file names, folders and drawings. If it is based on something real, say so in one line under the title: "Inspired by the ... Not made or approved by ..."

## 6. Versions and design standards

- `versions.py` holds the version, the design standard and the real builds of every model, and what each standard means. It writes [MODELS.md](MODELS.md). Never change MODELS.md by hand.
- New model: add it to `versions.py` with version 1 and the newest standard.
- Changed parts or building steps: raise the version by 1. Small fixes in words or colours don't count.
- Before you raise the standard of a model, check it against all the rules up to that number. If it misses one, say what is missing.
- New rules that matter for all models: add a new standard, and write down for every older model what it is missing.
- After a real build: write down which version was built, and put the feedback in LESSONS-LEARNED.md.
- Then run `python3 versions.py` and the script of the model. The cover shows the version and the standard.

## Checklist for a new model

- [ ] Only paper, and string, toothpicks or modelling clay if really needed
- [ ] One type of paper for all parts
- [ ] Preferred paper and weight written on the instructions page
- [ ] Any string, toothpicks or clay listed on the instructions page
- [ ] Every part drawn as many times as it is needed; each page printed once
- [ ] Parts moved forward to fill gaps; no large blank spaces or nearly empty pages
- [ ] Neutral name; "inspired by" line if the model is based on something real
- [ ] Added to `versions.py`, and MODELS.md written again
