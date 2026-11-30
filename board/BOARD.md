# Readiness board

**Readiness 92/100** (target 89). Weakest: **Accuracy**. Workstreams done: **14/14**. Last check-in: 2026-11-30T14:19:38Z.

| KPI | Score | | Target | Evidence |
|---|---:|---|---:|---|
| Accuracy | 95 | `██████████` | 95 | Four-perspective review: 9 doc claims corrected (R1 now +2.4 points from paper v3; /verify vs /run-skill-generator; deny rules need repo-root start; surface names). Remaining claims re-verified against 30 Nov docs |
| Citations | 97 | `██████████` | 95 | Source tags, citation coverage, relative links and #anchors all checked by tests/check_docs.py |
| Actionability | 92 | `█████████░` | 90 | Install route for each surface, terminal equivalents table, clearer /init step, CLAUDE.md example |
| Clarity | 91 | `█████████░` | 90 | README glossary, one consistent set of habits, setup in one canonical list |
| Upstream use | 87 | `█████████░` | 85 | claude.ai skill ZIPs pass Anthropic's own quick_validate.py from anthropics/skills |
| Proven effect | 85 | `████████░░` | 80 | 64 graded runs on Haiku and Sonnet: kit 16/16 vs 0/16 on missing facts, deny rule 8/8 vs 0/8, Stop hook alone 6/8 |
| Presentation | 92 | `█████████░` | 90 | Licence, trademark notice, CONTRIBUTING and SECURITY; badge relabelled |
| Robustness | 94 | `█████████░` | 90 | 51 offline tests, incl. hook bypasses and packaged-skill frontmatter; pinned CI actions; gitleaks allowlist |

| Workstream | Status | Progress | Next step |
|---|---|---:|---|
| Research refresh | done | 100% | Studies and eval findings in knowledge.md 3.9 |
| Upstream integration | done | 100% | Kit, playbook and knowledge.md defer to official plugins |
| Eval proof | done | 100% | 64 runs, 2 models, results and caveats published |
| README and logo | done | 100% | Pushed |
| Docs polish | done | 100% | Plain-English tables; cheapest-setup claim corrected against the data |
| CI and tests | done | 100% | CI green on main |
| Progress-board skill | done | 100% | Shipped in the kit; this board runs on it |
| All Claude surfaces | done | 100% | surfaces.md, claude.ai skill ZIPs, 200-character descriptions |
| Shift left | done | 100% | Session hooks, pre-commit, docs checks and link CI in this repo |
| No-prompt repo settings | done | 100% | Removed ask rules that prompt even in bypass mode; gotcha documented |
| Accuracy recheck | done | 100% | Sections 1-4 checked against 30 Nov docs |
| Clarity pass | done | 100% | knowledge.md and playbook summaries; long sentences split |
| Citation coverage check | done | 100% | Section-level source check in tests |
| Public-release review | done | 100% | Published as public joelio/prompter from one clean commit; private archive kept |

## Log

- `2026-11-30T14:19:38Z` Published: public joelio/prompter (one clean commit, MIT + CC BY 4.0, secret scanning on). Old history kept private as prompter-archive.
- `2026-11-30T14:14:55Z` Four independent reviews (accuracy, newcomer, release, surfaces). Transcript removed, licences added, claude.ai skill packaging fixed, hook bypasses closed, log times corrected to real commit times.
- `2026-11-30T12:45:10Z` Section 4 rechecked, knowledge.md summaries added, long sentences split. Every KPI now meets its target; loop stopped.
- `2026-11-30T12:35:58Z` Citations enforced per section, CLAUDE.md example added, eval chart in README. Citations, actionability and presentation now meet target.
- `2026-11-30T12:23:17Z` Loop restarted. Removed prompting ask rules. Rechecked knowledge.md 1-4 (3 fixes); playbook summaries added.
- `2026-11-30T12:18:55Z` Sonnet agrees with Haiku. Hook-only failures traced to the turn cap. surfaces.md and shift-left checks pushed; CI green. All workstreams done; loop stopped.
- `2026-11-30T12:00:58Z` Haiku eval complete: kit 15/15, bare 0/15. Stop hook alone rescued 3/5 bug fixes. README pushed. Sonnet running.
- `2026-11-30T11:56:57Z` CI green. README, knowledge.md (research, upstream) and playbook rewritten. Haiku eval: kit 100% vs 0% on all three tasks so far.
- `2026-11-30T11:49:42Z` Logo, eval harness and kpi-board skill built. Pilot eval: kit blocked the .env read that leaked without it.
- `2026-11-30T11:43:00Z` Board created with baseline scores. Loop set to check in every 10 minutes.
