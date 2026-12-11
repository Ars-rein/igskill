# Skill Router

<!-- GENERATED from kernel/skills.json by `python tools/brain.py skills --markdown`. Edit the JSON, not this file. -->

Before specialised work, find the task here and load its skills first. When several are listed, the first one leads and the rest support it. Skills hold current, tested guidance; memory doesn't. `python <AXL>/tools/brain.py skills --check` marks any listed skill that isn't installed on this machine.

Legend: `name` = a skill (invoke with the Skill tool or `/name`); `rbx-*` = a Roblox Studio MCP skill (load with `get_roblox_skill`); **Agents** = subagent types or Agency Agents personas; **MCP / tools** = the tools that verify the work.

## Process: plan, build, verify

These apply to every profile. `kickoff` and `batch` call them by name.

| Task | Skills | Agents | MCP / tools |
|---|---|---|---|
| Shape a vague idea into a spec (one question at a time) | `brainstorming` | Software Architect | — |
| Write the implementation plan for a milestone | `writing-plans`, `ponytail` | Plan | — |
| Execute a plan in this session | `executing-plans`, `test-driven-development` | — | — |
| Execute a plan with independent tasks | `subagent-driven-development`, `dispatching-parallel-agents` | builder + reviewer from 60_AGENTS | — |
| Cut over-engineering before writing code | `ponytail`, `simplify` | — | — |
| Bug, crash, flaky test, wrong output | `systematic-debugging` | — | graphify-mcp |
| Claim something is done | `verification-before-completion` | Reality Checker | — |
| Review a change | `code-review`, `requesting-code-review`, `receiving-code-review`, `security-review` | Code Reviewer | — |
| Isolate risky work / finish a branch | `using-git-worktrees`, `finishing-a-development-branch` | — | — |
| Run the app to see a change working | `run` | — | claude-in-chrome |
| Write or edit a skill (including axlOS skills) | `writing-skills`, `skill-creator` | — | — |

## Web: visual design and UI

Lead with one direction skill per page (design-taste-frontend for public pages, impeccable for product UI), then polish with the others.

| Task | Skills | Agents | MCP / tools |
|---|---|---|---|
| Landing page, marketing site, portfolio, hero (public pages) | `design-taste-frontend`, `ui-ux-pro-max:ui-ux-pro-max`, `emil-design-eng` | UI Designer, Frontend Developer | claude-in-chrome |
| Product UI: dashboards, settings, forms, onboarding, empty states | `impeccable`, `ui-ux-pro-max:ui-ux-pro-max`, `emil-design-eng` | UX Architect, UI Designer | claude-in-chrome |
| Design system, tokens, components | `ui-ux-pro-max:design-system`, `ui-ux-pro-max:ui-styling`, `impeccable`, `pick-ui-library` | UI Designer | — |
| Brand: colours, type, voice, logo brief | `ui-ux-pro-max:brand`, `brand-intake`, `replica-brand` | UI Designer | — |
| Banners, posters, static art, thumbnails | `ui-ux-pro-max:banner-design`, `canvas-design` | — | — |
| Apple-style interfaces, gestures, materials | `apple-design`, `emil-design-eng` | — | — |
| Mobile web feel (tap, 100vh, safe areas, PWA) | `mobile-native` | Frontend Developer | — |
| Stress-test a component with worst-case data | `break-ui` | UI Finish-Gate Reviewer | — |
| Finish gate before shipping UI | `impeccable`, `break-ui` | UI Finish-Gate Reviewer, Accessibility Auditor | claude-in-chrome |
| Charts, KPI tiles, dashboards | `dataviz` | Data Visualization Engineer | — |
| Toasts (Sonner) | `ask-sonner` | — | — |

## Web: motion and animation


| Task | Skills | Agents | MCP / tools |
|---|---|---|---|
| Add or build an animation | `animate`, `emil-design-eng` | — | — |
| Janky or dropped-frame animation | `animation-performance` | Performance Benchmarker | — |
| Review existing motion / audit a codebase | `review-animations`, `improve-animations` | — | — |
| Where should things animate? | `find-animation-opportunities` | — | — |
| Name a motion effect | `animation-vocabulary` | — | — |
| React Native / Expo motion and gestures | `animate-expo` | — | — |

## Web: build, backend, test, deploy

The replica-* skills work on any app, not only clones.

| Task | Skills | Agents | MCP / tools |
|---|---|---|---|
| Plan stack, schema, API | `replica-architect`, `writing-plans` | Software Architect, Backend Architect | — |
| Build screens with every state | `replica-build`, `impeccable` | Frontend Developer | claude-in-chrome |
| Auth, DB + RLS, Stripe, email, jobs | `replica-backend`, `security-review` | Backend Architect, Database Optimizer | postgres |
| E2E tests, QA, bug reports | `replica-test`, `test-driven-development` | Reality Checker, Accessibility Auditor | claude-in-chrome |
| Deploy to production on your domain | `replica-deploy` | — | — |
| LLM features (Claude API) | `claude-api` | AI Engineer | — |
| Swift / iOS | `write-swift` | — | — |
| Python code quality | `python-pro` | — | — |

## Clone lane (Replica)

Run in order through the `clone` command. Every step writes to `replica/`. Clean room only: behaviour and UX patterns, never code, assets, copy or trade dress.

| Task | Skills | Agents | MCP / tools |
|---|---|---|---|
| 1. Map the target: screens, flows, data model, features | `replica-recon` | UX Researcher | claude-in-chrome |
| 2. Stack, schema, API, build order | `replica-architect` | Software Architect | — |
| 3. Design system with original assets | `replica-design`, `impeccable` | UI Designer | — |
| 4. Build screen by screen | `replica-build` | Frontend Developer | — |
| 5. Backend: auth, DB, payments, email | `replica-backend` | Backend Architect | — |
| 6. Test every flow | `replica-test` | Reality Checker | claude-in-chrome |
| 7. Parity score and layout diff | `replica-diff` | — | — |
| 8. Read real reviews, find the gap and the angle | `replica-entrepreneur` | UX Researcher | — |
| 9. Name, palette, voice, leftover sweep | `replica-brand` | — | — |
| 10. Landing page, pricing, store listing | `replica-launch`, `design-taste-frontend` | — | — |
| 11. Preflight and ship | `replica-deploy` | — | — |

## Roblox

`roblox-game` leads every Roblox task and routes to its own references (security, DataStore, combat, monetization, GUI, performance). With Roblox Studio connected, call `list_roblox_skills` and load the `rbx-*` skill before you act.

| Task | Skills | Agents | MCP / tools |
|---|---|---|---|
| New experience: genre scaffold (simulator, tycoon, obby, RPG, horror, PvP) | `roblox-game`, `brainstorming` | Roblox Experience Designer, Game Designer | roblox-studio |
| Luau systems, Remotes, module architecture | `roblox-game`, `rbx-docs-search` | Roblox Systems Scripter | roblox-studio, rojo |
| Save/load data (DataStore, ProfileStore, session locking) | `roblox-game` | Roblox Systems Scripter | roblox-studio |
| Anti-exploit / security audit | `roblox-game`, `security-review` | Roblox Systems Scripter, Code Reviewer | roblox-studio |
| Debug at runtime (breakpoints, threads) | `rbx-debug`, `systematic-debugging` | — | roblox-studio |
| Unit tests for ModuleScripts | `rbx-unit-test`, `test-driven-development` | — | roblox-studio |
| Frame spikes, CPU/GPU, memory | `rbx-perf-profiling`, `rbx-scene-analysis` | Performance Benchmarker | roblox-studio |
| Lag, desync, rubber-banding | `rbx-network-simulator` | — | roblox-studio |
| UI across phone, tablet, console, PC | `rbx-device-simulator-lua`, `roblox-game` | UI Designer | roblox-studio |
| Game Passes, Developer Products, shops | `roblox-game`, `rbx-open-cloud-usage` | Roblox Experience Designer, Economy Designer | roblox-studio |
| Analytics funnels and economy events | `rbx-instrument-analytics` | Economy Designer | roblox-studio |
| Live config, feature flags, A/B tests | `rbx-configs-experimentation` | — | roblox-studio |
| Import a model (Blender/FBX/glTF) | `rbx-import-asset` | Technical Artist | roblox-studio |
| UGC avatar items: validation | `rbx-ugc-validation` | Roblox Avatar Creator | roblox-studio |
| Open Cloud scopes, 403s, HTTP allowlist | `rbx-permissions`, `rbx-open-cloud-usage` | — | roblox-studio |
| Generate meshes, materials, textures, scenes, animations | `roblox-game` | Technical Artist, Level Designer | roblox-studio (generate_mesh, generate_material, generate_scene, generate_animation) |
| Publish checklist | `roblox-game` | Reality Checker | roblox-studio |

## Game design

Write design intent to `brain/70_DESIGN.md` and evidence to `brain/80_PLAYTESTS.md`. The `design` and `playtest` commands drive this.

| Task | Skills | Agents | MCP / tools |
|---|---|---|---|
| Concept, pillars, hook | `brainstorming` | Game Designer | — |
| Core loop and progression | `brainstorming` | Game Designer | — |
| Economy, currencies, sources/sinks, pricing | `xlsx`, `dataviz` | Economy Designer | — |
| Levels, encounters, pacing, spatial flow | — | Level Designer | roblox-studio, engine-mcp |
| Story, quests, dialogue | — | Narrative Designer | — |
| Playable prototype to test a loop fast | `prototype`, `animate` | Rapid Prototyper | claude-in-chrome |
| Study a genre or a game's mechanics (clean room) | `replica-recon`, `replica-entrepreneur` | Game Designer, UX Researcher | — |
| Pitch deck / GDD export | `pptx`, `docx`, `docs` | — | — |
| Playtest plan and findings | `verification-before-completion` | Reality Checker, Evidence Collector | roblox-studio, claude-in-chrome, engine-mcp |

## Other engines

Install the persona with `workforce`. Only the coordinator drives the editor.

| Task | Skills | Agents | MCP / tools |
|---|---|---|---|
| Unity | `systematic-debugging`, `test-driven-development` | Unity Architect | engine-mcp |
| Godot | `systematic-debugging` | Godot Gameplay Scripter | engine-mcp |
| Unreal | `systematic-debugging` | Unreal Systems Engineer | engine-mcp |
| Web game (Phaser, Pixi, Three.js) | `animate`, `animation-performance`, `mobile-native` | Frontend Developer, Technical Artist | claude-in-chrome |

## Marketing and media

For trailers, launch posts, store art and social clips.

| Task | Skills | Agents | MCP / tools |
|---|---|---|---|
| Short motion clip from a brief | `motion-director`, `motion-brief-writer`, `motion-prompt-writer` | — | — |
| Launch / promo video | `launch-video`, `apple-launch-film`, `title-sequence-3d` | — | — |
| Explainer video | `vox-explainer` | — | — |
| Animated chart, milestone or stat | `animated-chart`, `milestone-reveal` | — | — |
| Animated cover / GIF / reel export | `loop-cover`, `reel-export`, `newsletter-promo` | — | — |
| Motion from a reference / effects | `reference-to-motion`, `motion-effects` | — | — |
| Brand setup for motion | `brand-intake` | — | — |
| Store listing, ASO, landing copy | `replica-launch` | App Store Optimizer | — |

## Documents and office files


| Task | Skills | Agents | MCP / tools |
|---|---|---|---|
| Shareable doc (default for write-ups) | `docs` | — | — |
| Word / PDF / slides / spreadsheet file | `docx`, `pdf`, `pptx`, `xlsx` | — | — |
| Google Docs/Sheets/Slides | `google-workspace` | — | — |

## Data and ML


| Task | Skills | Agents | MCP / tools |
|---|---|---|---|
| Notebooks | `jupyter-notebook` | — | — |
| Train / evaluate models | `senior-ml-engineer`, `pytorch-model-trainer` | AI Engineer, Model QA Specialist | — |
| Deep research with sources | `anthropic-skills:deep-research` | Research Synthesist | — |

## Rules

- Load the skill before acting, not after. If a listed skill is missing, say so and continue with the next one in the row.
- One direction skill per surface. Don't stack design-taste-frontend and impeccable on the same page; the others polish.
- Roblox: `roblox-game` first, then the `rbx-*` skill for the area. Never write Roblox APIs from memory when `rbx-docs-search` is available.
- Agents listed are subagent types available in the host, or Agency Agents personas installed with `workforce`. A persona must be in brain/60_AGENTS.md before batch uses it.
- Clone and study work follows AGENTS.md section 9 (clean room; mechanics, not a specific game's identity).
- When this file changes, regenerate the table: `python tools/brain.py skills --markdown > kernel/skill-router.md`.
