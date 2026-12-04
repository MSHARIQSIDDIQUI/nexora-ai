# Nexora Professional 1.0.0 RC1 — private pilot release gates

Candidate only; no automatic deployment. Previous development commit 4f2416c37a7affde870ad63e2e317697ce6e579d passed integration run 47261490061. Overture London live retrieval passed in run 47260553230 (100 of 522 matches); FSA not yet confirmed. Commercial readiness is not established.

## Before promoting
- Confirm full integration, Docker-hosted acceptance and legacy navigation tests on the exact candidate commit.
- Check live provider retest separately; disclose failures and dated snapshots rather than substitute them.
- Keep Render free plan, autoDeploy false and model execution disabled. No new paid services.
- Export current browser projects, legacy data and CRM backups. Professional and legacy records have separate storage; migration is not automatic.
- Preserve previous production commit and explicitly approve promotion before deploying. Verify authenticated /v1/release version, commit and build date after deployment; verify project creation, file generation, inspection and download. Roll back if any required check fails.

## Pilot boundaries
Single operator, browser-local project data; no guaranteed server persistence, multi-tenant access, independent arbitrary-code execution or certified client completion. Supported engines and manual ChatGPT bridge only. Do not market as autonomous or complete all 16 categories. Benchmark continues separately; no requirement to claim all 100 cases passed before a limited private pilot.
