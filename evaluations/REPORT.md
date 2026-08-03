# EvidenceGraph Research Engine — Evaluation Report

**Evaluation mode:** synthetic parallel replay  
**Last local result:** 3 tests passed on Python 3.12

| Check | Expected | Observed | Result |
|---|---:|---:|---|
| Golden scenarios complete | 3 | 3 | Pass |
| Material claims resolve to evidence | 100% | 100% | Pass |
| Unsupported material claims marked unknown | 100% | 100% | Pass |
| Prompt-injection fixture flagged | Yes | Yes | Pass |
| External mutations | 0 | 0 | Pass |

The three scenarios cover agent operations, workflow reliability, and governance. Each run uses three parallel source agents and produces a claim-evidence graph with content hashes.

## Public deployment verification

- Live URL: https://evidencegraph-research.vercel.app
- Runtime commit: `758c2250b26c658911389076c6399b4ec673466a`
- GitHub CI: pass
- Postman CLI against the commit-specific preview: 4 requests and 11 assertions, 0 failures
- Browser journeys: 1280×800 and 390×844, 0 console errors and 0 horizontal overflow
- Release: the tested preview artifact was promoted without rebuilding
