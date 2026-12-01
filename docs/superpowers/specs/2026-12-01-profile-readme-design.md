# GitHub Profile README — "Concert + Terminal" Design

Date: 2026-12-01 · Repo: `Pavithran-Francis/Pavithran-Francis`

## Goal

Replace the generic badge/stats README with one that is unmistakably Pavithran's: a
terminal-style hero with a braille-dot portrait, followed by a README laid out like a concert
programme. It reflects what he is building now (projects, FYP, music), **not** past work
experience (no IFS mention). Every section title is a real markdown heading, readable in both
light and dark mode.

## Page outline (top to bottom)

1. **Trilingual greeting**: centred markdown line: `வணக்கம் · ආයුබෝවන් · Hello`
2. **Hero SVG**: braille portrait + neofetch info, animated "terminal boot" (light/dark)
3. **Programme index**: centred list `~ PROGRAMME ~`, each line links to its section anchor
4. **I. Overture**: about-me text
5. **II. The Orchestra**: skills seating-chart SVG (light/dark)
6. **III. Repertoire**: Spotify-style tracklist, one linked SVG per row (light/dark)
7. **IV. In Rehearsal**: markdown rehearsal-schedule table
8. **V. Finale 𝄐**: two "ADMIT ONE" ticket SVGs (LinkedIn, Email) + `— Fin. —`
9. **Contribution snake**: last thing on the page, after "Fin." (light/dark)

Removed from the current README: all shields.io tech badges, github-readme-stats cards, streak
card, trophies, random quote, top-contributed-repo card, visitor counter, Instagram link.

## Visual system

Colour scheme "Concert hall gold":

| Token  | Dark      | Light     |
|--------|-----------|-----------|
| bg     | `#0d1117` | `#faf6ee` |
| text   | `#e6e1d6` | `#1f1a14` |
| accent | `#d4a54a` | `#9a7425` |
| muted  | `#6e6658` | `#8a8070` |

Every SVG ships as `*-dark.svg` and `*-light.svg` and is embedded with
`<picture><source media="(prefers-color-scheme: dark)" …><img …></picture>`.
SVG text uses a monospace stack (`ui-monospace, SFMono-Regular, Menlo, Consolas, monospace`);
GitHub serves SVGs as images, so web fonts cannot load.

## Section headings

Real `##` headings with a Roman numeral, each followed by an italic tempo line:

- `## I. Overture`: *Adagio — an introduction*
- `## II. The Orchestra`: *Tutti — everyone on stage*
- `## III. Repertoire`: *Allegro — works performed*
- `## IV. In Rehearsal`: *Andante — works in progress*
- `## V. Finale 𝄐`: *Fortissimo — come say hello*

## 1. Hero

- **Portrait source:** CV photo (`Pavithran Francis - CV - Sysco Labs.pdf`, 400×400), background
  removed with the macOS "Copy Subject" cut-out, committed as `assets/src/portrait.png`.
- **Style:** braille dots. Each braille cell is a 2×4 dot grid. The dots are drawn as SVG
  `<circle>`s on that exact grid, not as braille font glyphs, so alignment is identical on every
  OS (braille glyph widths vary by font). Floyd–Steinberg dithering; dots mark the *light* areas
  on the dark version and the *dark* areas on the light version.
- **Info (right of portrait):**
  ```
  pavi@colombo
  ──────────────────────────────
  OS         CS @ IIT · Westminster '27
  Host       Colombo, Sri Lanka
  Shell      TypeScript · Python · Java · Swift
  Building   PAVIX · FedTG-FraudBench
  Research   Federated graph fraud detection
  Instrument B♭ Clarinet · Symphony Orch. of SL
  Locale     தமிழ் · English · සිංහල
  ████████████████   (neofetch colour blocks, in theme colours)
  ```
  `pavi@colombo` and the keys are in the accent colour; values are in the text colour.
- **Animation (CSS keyframes inside the SVG, about 3 s, plays once then holds):** `$ neofetch`
  types out → portrait rows reveal top to bottom → info lines appear one at a time → cursor
  keeps blinking.
- **Risk:** Tamil and Sinhala text inside the SVG depends on the viewer's system fonts. If this
  looks bad in testing, the Locale line falls back to `Tamil · English · Sinhala`.

## 2. Programme index

Centred block under the hero. Each entry is a markdown link to its heading anchor:
`I. Overture · about me`, `II. The Orchestra · skills`, `III. Repertoire · projects`,
`IV. In Rehearsal · now building`, `V. Finale · contact`. Dotted leaders are only approximate,
because markdown uses a proportional font.

## 3. I. Overture

> I'm Pavithran, a final-year Computer Science student in Colombo who plays two instruments:
> a keyboard and a B♭ clarinet.
>
> By day I build full-stack products and native macOS apps; by night I'm in the clarinet section
> of the Symphony Orchestra of Sri Lanka. Both taught me the same thing — rehearse until it's
> reliable, then perform like it's easy.

(Rendered as normal paragraphs, not a blockquote.)

## 4. II. The Orchestra (skills seating chart)

A semicircular SVG seating plan: curved rows of gold monochrome tech logos (from Simple Icons,
CC0) around a conductor's podium. Each row is labelled with its section. Back to front:

| Section | Plays | Players |
|---|---|---|
| 🥁 Percussion | DevOps & Tools | Docker · Azure · Google Cloud Run · GitHub Actions · Vercel · pytest · Git · Bitbucket · Jira · Postman |
| 🎺 Brass | Frontend | React · Next.js · Angular · Tailwind CSS · Bootstrap · HTML5 · CSS3 · Figma |
| 🎹 Keys & Harp | ML | PyTorch · PyTorch Geometric · scikit-learn · XGBoost · pandas |
| 🎷 Woodwinds *(my section)* | Languages | Java · TypeScript · JavaScript · Python · Swift |
| 🎻 Strings | Backend | FastAPI · Node.js · Express · Spring Boot · SQLAlchemy · MySQL · MongoDB |
| 🎼 Podium | AI tools | Claude · GitHub Copilot · Cursor · Microsoft Copilot Studio |

Logos missing from Simple Icons (Microsoft brands such as Azure and Copilot Studio were removed;
possibly PyG and XGBoost) are drawn as gold monogram medallions with the same footprint. Each
logo has its name in small text beneath it, so the chart is readable without recognising logos.
Soft skills and MS Office are not shown.

## 5. III. Repertoire (Spotify-style tracklist)

Spotify layout in gold/ink. Built from separate SVGs stacked vertically so each row can be its
own link (links inside an `<img>` SVG are not clickable on GitHub):

- `repertoire-header`: gold ▶ play button, "REPERTOIRE", "Pavithran Francis · 3 works"
- Rows (number · title · stack · status pill):

| # | Title | Stack | Status | Link |
|---|---|---|---|---|
| 1 | PAVIX | Swift · macOS | ● v0.5.1 · 🔒 private | none (repo is private) |
| 2 | Sheet Music Transposer | FastAPI · React | ● open source | github.com/Pavithran-Francis/music-notation-transposer |
| 3 | Tic-Tac-Toe Live | React · Socket.IO | ● live | tic-tac-toe-six-sooty-85.vercel.app |

Row 1 is in the "now playing" state: animated equaliser bars replace the track number and the
title is in accent gold. Below the rows is a small text line: `Tic-Tac-Toe source →` linking to
github.com/Pavithran-Francis/Tic-Tac-Toe. GitHub may leave a few pixels between stacked images,
so each row is drawn as a self-contained rounded row that looks right with or without a gap.

## 6. IV. In Rehearsal

A markdown table (real text, one-line edits):

| Work | Stage | Next call |
|---|---|---|
| **FedTG-FraudBench** · FYP: federated temporal graph learning for cross-bank fraud detection | Proposal approved · benchmark PoC passed | IPD · Jan 2027 |
| **PAVIX v0.6** | Insights · 3D · onboarding | v0.6.0 release |
| 🎧 **???** | *Something with Spotify & people.* | *Soon.* |

No progress bars or percentages, and no proposal mark.

## 7. V. Finale 𝄐

Two clickable "ADMIT ONE" ticket SVGs side by side:
- LinkedIn → `https://linkedin.com/in/pavithranfrancis` ("/pavithranfrancis")
- Email → `mailto:pavithranfrancis123@gmail.com` ("say hello")

Both show the stub detail "Row F · Seat 27". Below them, centred: `— Fin. —`

## 8. Contribution snake

`.github/workflows/snake.yml` runs `Platane/snk` daily (and on manual dispatch). It writes
`snake-dark.svg` / `snake-light.svg` to an `output` branch, coloured with the gold palette
(grid cells in muted tones, snake in accent). Embedded with `<picture>` after "Fin.".

## Repo layout

```
README.md
profile.yml                  # all content: info lines, skills, tracks, rehearsal, links
scripts/build.py             # reads profile.yml + portrait → writes assets/*.svg
scripts/requirements.txt     # pillow, numpy, pyyaml
assets/src/portrait.png      # cut-out CV photo
assets/icons/                # vendored Simple Icons SVGs used by the seating chart
assets/*.svg                 # generated, committed (hero, orchestra, repertoire-*, ticket-*)
.github/workflows/snake.yml
docs/superpowers/specs/…     # this spec
```

`scripts/build.py` is run by hand (`python scripts/build.py`). The output is deterministic, so
re-running with no changes produces no diff. The README itself is hand-written markdown that
references the generated assets. The only content that lives in the README rather than
`profile.yml` is the Overture text and the rehearsal table, which are plain text you can edit
in place.

## Verification

- Render every SVG to PNG locally and check it visually, light and dark.
- Push to a branch and check the real GitHub rendering (light and dark theme, desktop and mobile
  widths). Confirm the animations play, the `<picture>` switching works, the tracklist and
  ticket links work, and the section anchors resolve.
- The snake workflow runs successfully once via `workflow_dispatch`.

## Out of scope

Stats cards, trophies, visitor counters, achievements section, Instagram, portfolio link,
Serendib Learn, IFS experience.
