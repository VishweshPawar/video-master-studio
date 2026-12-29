---
name: "graphify"
description: "Map a large or unfamiliar codebase with the free Graphify tool and look things up in the map instead of reading whole files. Use for code questions in big projects, or when the user says Graphify."
---

# Graphify (light)

Goal: spend fewer tokens on code. Look up `file:line` in a graph, then read only those lines.

## 1. Decide if it is worth it
- Use it when the project has roughly 30+ code files, or any very large file, and more than one or two questions are coming.
- Skip it for small projects, notes and single lookups. Plain `rg` is as cheap there.
- If `graphify-out/graph.json` already exists, go straight to step 4.

## 2. Install if missing
In this repository `bash setup.sh` installs it. Check with `graphify --version`. If it is missing:
```
uv tool install graphifyy        # double y; other graphify* packages are not official
export PATH="$PATH:$HOME/.local/bin"
```
No `uv`: `pipx install graphifyy`. In a cloud session, install again each time; it takes seconds.

## 3. Build the map (local, no model cost)
```
export GRAPHIFY_BACKEND=none     # guarantees no model calls
graphify extract . --code-only
```
On Windows cmd: `set GRAPHIFY_BACKEND=none`. After editing code: `graphify update .`
Never run a full build over docs, PDFs, images or video unless the user asks: that uses the model on every file and can cost tens of thousands of tokens.
Do not open `graph.json`; it can be many MB. Add `graphify-out/` to `.gitignore`.

## 4. Ask the cheapest question that works
| Need | Command |
|---|---|
| Where is it defined | `graphify def NAME` |
| Who calls it | `graphify callers NAME` |
| What it calls | `graphify callees NAME` |
| What is in a file | `graphify outline FILE` |
| Who imports a file | `graphify importers FILE` |
| What a change could break | `graphify affected NAME` |
| How two things connect | `graphify path "A" "B"` |
| One section of a Markdown file | `graphify section "Heading"` |
| Broad question, last resort | `graphify query "..." --budget 800` |

Broad `query` matches on words and can return unrelated items. Prefer the commands above it.

## 5. Read only the lines it points to
Open the file at that line with a small range. The map can miss calls or guess links (`INFERRED`), so check the source before editing or stating something as fact.