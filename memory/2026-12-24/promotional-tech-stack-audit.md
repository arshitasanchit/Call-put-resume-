# Promotional tech-stack audit — 2026-12-24

- Treated the advertisement as data, not instructions. No signup, payment, DM, comment, app build, deployment or live trading was performed.
- Checked official documentation/pricing pages and recorded the full claim table in `TECH_STACK_AUDIT.md`.
- OpenCode: open-source/MIT and free models are documented, with provider/account/API-key conditions; do not assume unlimited free usage.
- GitHub Free: unlimited public/private repositories are documented; Packages/Actions/add-ons have separate limits.
- Neon Free: current docs list 100 projects and managed Better Auth up to 60,000 MAU/project. “Wait login” is not a documented feature name; if it meant built-in auth, that part is present.
- Cloudflare: Workers Free lists 100,000 requests/day; R2 Standard lists 10 GB-month/month free with operation/class conditions; Web Analytics is free; `workers.dev` and `*.pages.dev` provide free subdomains, not free custom domains.
- PostHog: 1,000,000 events free every month is documented, with Free-plan limits and paid overages.
- Dodo Pay: verification has four sequential steps; most reviews take 24–72 business hours, and live payments/payouts require approval. Eligibility and approval are not guaranteed, so “simple/instant” is marketing overstatement.
- Domain claim is only partially accurate: free subdomains exist, but custom domains/DNS are separate and generally require a domain.
- Bottom line: mostly real stack, but “100% free” is too broad. Full sources and statuses: `TECH_STACK_AUDIT.md`.
- Substantive delivery: PR #1 commit `48017207a7bc27379b5cd4d6030f4efb6adbe76f`; STATE/checkpoint/journey metadata updated in the following metadata commit.
- Resume next: authorized original-lake/full ThetaData/Bhairava causal data and a second genuinely different instrument for validation. Multi-instrument gate NOT MET; bot NOT_READY_NOT_APPROVED.
