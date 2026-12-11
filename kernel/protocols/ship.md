# Protocol: ship

`ship`: a preflight gate, then a guided release. **Nothing goes live without the
human's explicit go.** The human does every account, payment and key step. Pick the
gate from the profile's `ship_gate`.

## Gate: web (web-frontend, web-fullstack, web-game, backend, ai-data, cli)
Follow `/replica-deploy` Step 1 (preflight), adapted:
```
npm run build                 # must pass
npx playwright test           # if e2e exists
python <replica-diff>/parity.py replica/features.csv           # only if this is a clone
python <replica-brand>/sweep.py . --config replica/brand.json  # only if this is a clone
```
Plus: no open S1/S2 bugs, an axe scan clean on key pages, Lighthouse mobile performance
and accessibility checked, privacy and terms pages if you collect data, OG image, favicon,
titles. Web games: also a mobile touch test and audio unlock. Then `/replica-deploy` Steps 2+ for
production services, DNS and monitoring.

## Gate: roblox
Load `roblox-game` and follow its `workflows/publish-checklist.md`, plus:
- [ ] **Security audit** (`roblox-game` → `workflows/security-audit.md`): every Remote is validated on the server; no client-owned currency or stats
- [ ] **Data safety:** session locking, BindToClose saves, a schema version, a tested migration; DataStore budget respected
- [ ] **Purchases:** ProcessReceipt is idempotent and grants are saved before PurchaseGranted; Game Pass checks happen on the server
- [ ] **Monetization audit** (`workflows/monetization-audit.md`) against the 70_DESIGN stance; odds shown for paid random items
- [ ] **Performance:** `rbx-perf-profiling` on a mobile profile; memory within budget (`rbx-scene-analysis`)
- [ ] **Devices:** UI checked with `rbx-device-simulator-lua` (phone, tablet, console, PC)
- [ ] **Network:** `rbx-network-simulator` at high latency; no desync on the core loop
- [ ] **Experience settings:** maturity/content questionnaire, age guidelines, thumbnails and icon are original, description accurate
- [ ] **UGC** (if any): `rbx-ugc-validation` passes
- [ ] **Analytics:** core funnel events are live (`rbx-instrument-analytics`)
- [ ] Latest playtest verdict is `pass` or `mixed` with accepted risks
Then the human publishes from Studio (File → Publish), or you use `rbx-open-cloud-usage` for
places, passes and products with their key.

## Gate: engine / mobile
A release build with zero errors, the platform's store checklist (age rating, privacy
labels, screenshots), and a crash-free playtest on target hardware.

## Gate: design / docs
Export (`pptx` / `docx` / `pdf` / `docs`), proofread, and the human sends it.

## After the gate
Write the results to `replica/deploy.md` (clones) or a `### DEC-n: Release <version>`
decision. Then ask: **"Ship <version> to <target> now?"** On yes, guide the steps. Afterwards,
set the milestone to done at `shutdown` and `current_build` to the shipped version.
