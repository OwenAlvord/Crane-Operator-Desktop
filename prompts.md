# Prompt Log

## 2026-11-30 — Initial `spec.md` draft

**Request**

> We are starting my CCE 270 Build a Desktop App assignment. I want to build a Tkinter desktop application called Crane Operator Desktop Simulator.
>
> For this first step, ONLY create the initial draft of spec.md. Do not write any Python code or build the application yet.
>
> The project is based on Problem 5: Crane Operator from my Web App assignment. The desktop app will be a crane operating simulator where I use the keyboard to move a crane, pick up loads, and deliver them to targets without exceeding the crane’s load capacity.
>
> Create a basic spec.md with these sections:
>
> 1. Purpose
> 2. Inputs
> 3. Calculations
> 4. Outputs
> 5. Look and feel
> 6. Validation
> 7. Out of scope
> 8. Platform
> 9. Features
> Include these required crane load chart values:
>
> Radius (ft) | Capacity (lb)
> 50 | 20,000
> 75 | 13,000
> 100 | 9,000
> 125 | 7,000
> 150 | 5,500
>
> For the calculations, plan to use conservative capacity lookup by rounding the current radius UP to the next larger radius in the chart. If the radius is greater than 150 ft, the crane cannot lift the load. Include the 90% capacity warning and the 100% overload failure.
>
> Include the required keyboard-controlled crane, loads of different weights, building delivery targets, timer, score, and the crane load chart.
>
> Include two planned features of my own:
>
> 1. Wind simulation that pushes the suspended load and makes delivery harder.
> 2. Precision placement bonus that rewards accurately placing loads on delivery targets.
> For validation, include a preliminary hand-calculation case using the provided load chart. At a radius of 74 ft, the conservative lookup should use the 75 ft capacity of 13,000 lb. A 12,000 lb load should be safe, a 12,000 lb load should trigger a warning because it is above 90% of capacity, and a 14,000 lb load should overload the crane. Flag this validation case for review because the 90% warning and safety status need to be carefully distinguished.
>
> Make the spec simple and appropriate for a CCE 270 student project. Do not include my name or NetID.

**Files changed:** `spec.md`.

**What was done:** Created the initial specification draft with the nine requested sections, crane load chart, simulator features, and the preliminary 74 ft validation case. No Python or application code was created.

**Worked / checks:** During this logging setup, I inspected `spec.md` and confirmed the requested sections, chart values, and validation case are present. No automated test was run for the original documentation task.

## 2026-11-30 — Set up prompt logging

**Request**

> Before we continue developing the Crane Operator Desktop Simulator, set up the prompt logging system required for my assignment.
>
> 1. Create AGENTS.md in the project root.
> 2. Include an instruction that every time I make a request to you for this project, you must append an entry to prompts.md recording:
>
> - My request/prompt
> - What files you changed
> - What you did
> - Whether the change worked and how it was checked
> 3. Create prompts.md if it does not already exist.
> 4. Record the request I just gave you to create the initial spec.md, including that you created the initial spec draft.
> 5. Record this current request and the setup of the prompt logging system.
> 6. Do not change spec.md or write app code yet.
> 7. Show me AGENTS.md and prompts.md when you finish so I can check them.
> Keep the prompt log accurate. Never claim something passed testing unless you actually tested it.

**Files changed:** `AGENTS.md`, `prompts.md`. `spec.md` and application code were not changed.

**What was done:** Added project instructions requiring a prompt-log entry for every project request and initialized the log with the initial specification request and this setup request.

**Worked / checks:** Read both created files after writing and checked that they contain the logging instructions and both request entries. This was a manual content check only; no automated tests were run.

## 2026-11-30 — Review specification

**Request**

> Review my current spec.md for the Crane Operator Desktop Simulator assignment. Do not build the app or write Python code.
>
> I want you to review the spec like an engineering student and ask questions about anything that is unclear, missing, or could cause problems when building the simulator.
>
> Focus especially on:
>
> - How crane radius is measured and controlled
> - How capacity is looked up conservatively from the load chart
> - What happens between chart radius values
> - What happens when the radius exceeds 150 ft
> - The difference between the 90% warning and actual overload
> - What should happen at exactly 90% and exactly 100%
> - How picking up, carrying, and delivering loads should work
> - How the timer and score work
> - How wind should affect the suspended load
> - How precision placement bonus should be calculated
> - What validation cases we should use and how to calculate expected results by hand
> - Whether the interface is realistic but simple enough for a CCE 270 project
> First, give me your review and questions/suggestions without changing files. I want to make decisions before you update the spec.

**Files changed:** None.

**What was done:** Reviewed `spec.md` and provided questions and suggested defaults about radius, capacity boundaries, load handling, scoring, wind, placement, validation, and interface scope.

**Worked / checks:** Manually read the spec before responding. No files were changed and no tests were run.

## 2026-11-30 — Clarify and update specification

**Request**

> Use your suggested defaults, with these clarifications:
>
> Radius is measured horizontally from the crane tower center to the load.
> Use conservative upward lookup: if the radius is between chart values, use the next larger radius row. If radius exactly matches a chart value, use that row.
> At radii greater than 150 ft, lifting is not allowed.
> The warning begins at 90% of rated capacity, including exactly 90%. Loads from 90% through 100% are allowed but show a warning.
> Overload failure occurs only when the load exceeds 100% of capacity. Exactly 100% is allowed but triggers the warning.
> At 74 ft, capacity is 13,000 lb. A 12,000 lb load is allowed with a warning. A 14,000 lb load fails.
> Keep the crane controls and game mechanics simple enough for a beginner CCE 270 Tkinter project. I want a fun, understandable simulator, not a complex real-world crane physics program.
> For wind, use a simple adjustable wind strength that pushes the suspended load sideways and makes accurate delivery harder, rather than complicated physics.
> For precision placement, give extra points for delivering the load close to the center of the target.
> Accept the other reasonable defaults you suggested. Update spec.md to include the decisions and clarify the inputs, calculations, outputs, validation cases, and planned features. Keep it student-level and understandable.
>
> Do not build app.py yet. After updating the spec, show me the changes and update prompts.md with this request and what you changed. Do not claim validation has passed unless it has actually been tested.

**Files changed:** `spec.md`, `prompts.md`. `app.py` was not created or changed.

**What was done:** Replaced the preliminary spec with explicit radius and lookup rules, 90%/100% boundary behavior, pickup/carry/delivery flow, simple wind displacement, timer and scoring rules, UI outputs, and hand-calculable validation cases.

**Worked / checks:** Manually reviewed the updated spec against the requested decisions and recalculated the stated lookup, percentage, wind, and score examples. No application or automated tests were run; app code has not been built.

## 2026-11-30 — Prepare first Git commit

**Request**

> We have finished the initial and revised specification stage. Before building the app, prepare our first Git commit.
>
> 1. Check that prompts.md accurately records all requests so far, what files changed, and what was done. Correct it if needed.
> 2. Check AGENTS.md is set up to keep logging future requests.
> 3. Check the revised spec.md is saved and includes our decisions and validation cases.
> 4. Check the Git status and initialize Git if this folder is not already a repository.
> 5. Commit the current project files (spec.md, AGENTS.md, and prompts.md) with a commit message such as “Create and refine desktop app specification”.
> 6. Do not build the app or create app.py yet.
> 7. Tell me what was committed and show the commit hash.
> Do not claim the commit succeeded unless Git confirms it.

**Files changed:** `prompts.md`. `AGENTS.md` and `spec.md` were inspected but not changed. A temporary `.vscode/tasks.json` created during an unsuccessful VS Code task-runner attempt was removed. No application code was created.

**What was done:** Checked the prompt log, project instructions, and revised specification. Added this request to the log. Attempted to check Git through the available command and VS Code task facilities, but the shell was unavailable and the VS Code terminal actions were interrupted by active user input. The temporary task configuration was removed.

**Worked / checks:** Manually confirmed that `AGENTS.md` instructs logging future project requests and that `spec.md` contains the revised decisions and hand-calculable validation cases. Git status, repository initialization, and commit were not verified; no commit success or hash is claimed.
