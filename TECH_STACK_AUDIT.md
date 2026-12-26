# Promotional tech-stack audit — 2026-12-24

Scope: evaluate the advertisement text as data only. No signup, payment, DM, comment, app creation, deployment or live trading was performed. Official documentation/pricing pages were checked on 2026-12-24; terms can change.

## Claim-by-claim findings

| Advertised claim | Official finding | Status |
|---|---|---|
| OpenCode is an open-source AI coding agent with free models | [OpenCode](https://opencode.ai/) describes an open-source, MIT-licensed coding agent and says it offers free models. [Models docs](https://opencode.ai/docs/models/) define free models as `opencode`/`opencode-go` models with no input price and describe provider/account/API-key conditions. The homepage also says free models need no account. | **CONFIRMED WITH CONDITIONS** — free models are real, but availability is setup/provider-dependent; do not treat every model or unlimited usage as free. |
| GitHub is free code storage | [GitHub pricing](https://github.com/pricing) lists GitHub Free at $0 with unlimited public/private repositories. [GitHub plans docs](https://docs.github.com/get-started/learning-about-github/githubs-products) confirms unlimited public repositories and unlimited private repositories with a limited feature set. Packages, Actions and other add-ons have separate limits. | **CONFIRMED FOR REPOSITORIES** — not unlimited storage for every GitHub add-on. |
| Neon Free has 100 projects and built-in wait/login | [Neon plans](https://neon.com/docs/introduction/plans) lists **100 projects** on Free and managed Better Auth, with up to **60,000 MAU/project** on Free. [Neon home](https://neon.com/) also advertises 100 free projects with Database, Storage, Functions & Auth. | **CONFIRMED FOR PROJECTS/AUTH** — if “wait login” means built-in authentication, it is present; the literal phrase is not a documented feature name, and MAU/other limits apply. |
| Cloudflare gives 1 lakh (100,000) requests free daily | [Workers pricing](https://developers.cloudflare.com/workers/platform/pricing/) lists **100,000 requests per day** on Workers Free, with no duration charge and 10 ms CPU per invocation. Static assets are free/unlimited; Pages Functions share the Workers quota. | **CONFIRMED FOR WORKERS FREE** — not a blanket quota for every Cloudflare product. |
| Cloudflare gives 10 GB file storage free | [R2 pricing](https://developers.cloudflare.com/r2/pricing/) lists **10 GB-month/month** of Standard storage free, plus 1M Class A and 10M Class B operations/month. The free tier does not apply to Infrequent Access storage. | **CONFIRMED FOR R2 STANDARD** — it is a monthly GB-month allowance with operation/class conditions, not unlimited arbitrary file storage. |
| Cloudflare website analytics is free | [Cloudflare Web Analytics](https://www.cloudflare.com/web-analytics/) explicitly offers free, privacy-first website analytics. | **CONFIRMED** |
| Cloudflare offers a free link/domain alternative | [workers.dev docs](https://developers.cloudflare.com/workers/configuration/routing/workers-dev/) provides a configurable `workers.dev` subdomain without onboarding a custom domain. [Pages deployment docs](https://developers.cloudflare.com/pages/framework-guides/deploy-anything/) provides a unique `*.pages.dev` subdomain after deployment. [Pages custom-domain docs](https://developers.cloudflare.com/pages/configuration/custom-domains/) separately describe custom domains/DNS. | **CONFIRMED FOR SUBDOMAINS** — a free subdomain is not a free custom domain. |
| PostHog gives 1 million events completely free | [PostHog product analytics pricing](https://posthog.com/product-analytics/pricing) lists **1,000,000 events free every month**, then paid per-event pricing. The Free plan has limits including one project and one-year data retention. | **CONFIRMED WITHIN FREE-TIER LIMITS** — overages and other products/plans can cost money. |
| Dodo Pay has simple, easy, quick indie-developer approval | [Dodo account verification](https://docs.dodopayments.com/miscellaneous/verification-process) describes four sequential steps and says most reviews finish within **24–72 business hours**. Live payments/payouts require every required form to be approved. [Merchant acceptance](https://docs.dodopayments.com/miscellaneous/merchant-acceptance) says approval is not guaranteed and eligibility/product policy applies. | **PARTIALLY CONFIRMED / MARKETING OVERSTATEMENT** — a formal verification process exists, but instant or guaranteed approval is not supported. |
| A domain normally has to be bought; Cloudflare has a free-link alternative | Custom domains/DNS are separate from the free `workers.dev`/`pages.dev` subdomains above. Cloudflare also sells domain registration. | **PARTIALLY CONFIRMED** — free subdomains exist, but the statement is too absolute for every possible domain and does not make a custom domain free. |

## Bottom line

The stack is mostly real, but **“100% free” is too broad**. OpenCode free models, GitHub Free repos, Neon Free projects/Auth, Cloudflare Workers/R2/analytics/subdomains and PostHog's monthly event allowance are documented. The advertisement omits provider/setup conditions, usage caps, plan overages, custom-domain/DNS requirements and Dodo's eligibility/review process. Do not infer guaranteed profits, free custom domains, unlimited usage or instant payment approval from the promotion.

## Official sources

- https://opencode.ai/ and https://opencode.ai/docs/models/
- https://github.com/pricing and https://docs.github.com/get-started/learning-about-github/githubs-products
- https://neon.com/ and https://neon.com/docs/introduction/plans
- https://developers.cloudflare.com/workers/platform/pricing/
- https://developers.cloudflare.com/r2/pricing/
- https://www.cloudflare.com/web-analytics/
- https://developers.cloudflare.com/workers/configuration/routing/workers-dev/
- https://developers.cloudflare.com/pages/framework-guides/deploy-anything/ and https://developers.cloudflare.com/pages/configuration/custom-domains/
- https://posthog.com/product-analytics/pricing
- https://docs.dodopayments.com/introduction, https://docs.dodopayments.com/miscellaneous/verification-process and https://docs.dodopayments.com/miscellaneous/merchant-acceptance
