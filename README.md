<p align="center">
  <a href="https://get-tau.com">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="assets/brand/wordmark-dark.svg">
      <img alt="Tau" src="assets/brand/wordmark-light.svg" width="270">
    </picture>
  </a>
</p>

<h1 align="center">Tau - Remote Jobs Finder Claude Skills</h1>

<p align="center">Build remote job searches for places you can work and check the fine print before applying with open-source Claude skills from <a href="https://get-tau.com">Tau</a>.</p>

<p align="center"><a href="#workflow-preview">Workflow preview</a> · <a href="#quick-start">Quick start</a> · <a href="#related-tau-repositories">Related repositories</a> · <a href="#license">License</a></p>

<p align="center">
  <a href="https://get-tau.com"><img alt="Tau" src="https://img.shields.io/badge/Tau-6d5dfb"></a>
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-16a34a"></a>
  <a href="https://agentskills.io/"><img alt="Agent Skills" src="https://img.shields.io/badge/Agent_Skills-SKILL.md-6b7280"></a>
</p>

## Workflow preview

<p align="center"><img src="assets/features/skill-comparison.gif" width="1280" height="640" alt="Remote job search comparison: Claude skills generate search links and quote hiring restrictions; a fictional Tau Pro example shows LinkedIn Easy Apply matches and approval."></p>

| Capability | Without <a href="https://get-tau.com">Tau</a> | With <a href="https://get-tau.com">Tau</a> |
| --- | :---: | :---: |
| Build remote job search bookmarks by role and work location | ✅ | ✅ |
| Quote location, timezone and in-office conditions from a posting | ✅ | ✅ |
| Find matching LinkedIn Easy Apply jobs from your resume | ❌ | ✅ |
| Submit approved Easy Apply applications from your LinkedIn account | ❌ | ✅ |
| Use optional Autopilot within plan limits (Pro and Max) | ❌ | ✅ |

Use the skills to find remote listings and check where an employer can hire. Tau separately finds matching LinkedIn Easy Apply jobs and can submit applications from your account. [Connect Tau](https://get-tau.com/pricing)

**Without the skill.** Search every role and work location on each board. Read the posting for hiring geography, working hours and any in-person requirement.

**Subscription.** Starter is $49/month with approval per job and up to 5 applications/day (100/month). Pro is $99/month with up to 10/day (300/month), optional Autopilot and optional tailored resumes. Max is $199/month with up to 15/day and hiring-manager messages. The 5-day free trial requires a card and allows up to 5 applications/day.

**Connected source.** The skills run on files you supply. There is no API or MCP connection with Tau, which connects separately to your LinkedIn account.

## Overview

A remote tag says where the work happens. The posting can still restrict where the employer hires, which hours you must work or how often you come into an office. Use the two skills together to search by work location and inspect those requirements before applying.

- [Remote Job Search Links](skills/remote-job-search-links/SKILL.md) builds LinkedIn Remote searches from your titles, keywords and work locations, plus country browse links on two remote-only boards for supported countries.
- [Remote Eligibility Check](skills/remote-eligibility-check/SKILL.md) compares your stated location with supported hiring rules and quotes evidence about location, hours and in-person work.

## Quick start

### Build and inspect remote job search links

Run both scripts from the repository root with Python 3.9 or newer.

```sh
python3 skills/remote-job-search-links/scripts/build_remote_search.py examples/remote-brief.json
python3 skills/remote-eligibility-check/scripts/check_remote.py examples/remote-posting.md examples/candidate-location.json
```

The [search report](examples/remote-search-links.md) has two location rows, United States and Canada. The [eligibility report](examples/remote-eligibility.md) classifies the posting as `Country or region restricted` and finds a location match for Ontario, Canada, plus an Eastern Time overlap requirement to confirm.

### Run the installed audit

Copy [the sample brief](examples/remote-brief.json), [posting](examples/remote-posting.md) and [candidate location](examples/candidate-location.json) into a working directory, then open Claude Code there.

> Use the remote-job-search-links skill with remote-brief.json. Return the Markdown report.

> Use the remote-eligibility-check skill with remote-posting.md and candidate-location.json. Return the Markdown report.

Compare the results with the [saved examples and live runs](examples/README.md).

## Install

### Install from an extracted copy

Download or clone this repository. Add the directory containing `.claude-plugin/marketplace.json` as a local marketplace using its absolute path. Install the plugin to add both skills.

```sh
claude plugin marketplace add "/absolute/path/to/extracted-repository"
claude plugin install tau-remote-jobs-finder@tau-remote-jobs-finder
```

### Install from GitHub

Enter these commands in Claude Code to install both remote job search skills from the GitHub marketplace.

```text
/plugin marketplace add ArsenOria/tau-remote-jobs-finder-skills
/plugin install tau-remote-jobs-finder@tau-remote-jobs-finder
```

**Portable skill package.** For a client that accepts individual skills as ZIP files, zip the desired folder under `skills/` with the repository's LICENSE and NOTICE. Keep each script and its references with its SKILL.md. The scripts need Python 3.9 or newer.

<details>
<summary>Update the skills</summary>

Pull the latest copy if installed from a local checkout, refresh the marketplace and rerun the quick start.

```sh
claude plugin marketplace update tau-remote-jobs-finder
```

</details>

## Skills

| Skill | Ask Claude | What you get |
| --- | --- | --- |
| [Remote Job Search Links](skills/remote-job-search-links/SKILL.md) | Find remote analyst jobs in the United States and Canada with SQL, excluding senior roles. | Remote search and country browse links with a working-hours reminder. |
| [Remote Eligibility Check](skills/remote-eligibility-check/SKILL.md) | Can I work from Ontario based on this remote job posting? | Location classification, comparison and quoted requirements for schedule and authorization. |

## What to export

| Task | Report or file |
| --- | --- |
| Find remote searches | [Search brief JSON with roles, work locations and optional search terms](examples/remote-brief.json) |
| Review a posting | [Posting excerpt containing location and hours](examples/remote-posting.md) |
| Compare your work location | [Candidate location JSON with country and optional region and working hours](examples/candidate-location.json) |

Paste the posting text and supply only the work location and schedule details needed for comparison. No platform export is required.

## On your own or with <a href="https://get-tau.com">Tau</a>

**Local files.** Use the local JSON brief and posting excerpt to open remote job searches and review individual descriptions. Both skills work offline and require no Tau account.

**Tau connector.** A Tau plan can find matching Easy Apply jobs on LinkedIn and submit approved applications from your account. On Pro and Max you can turn on Autopilot and set the minimum match threshold. These skills stay available as a separate review of postings and broader board searches.

### Connect <a href="https://get-tau.com">Tau</a>

1. Choose a [Tau plan](https://get-tau.com/pricing) and connect your LinkedIn account in Tau.
2. Enter your target jobs and work locations separately in Tau.
3. Review matching Easy Apply jobs and approve applications, or configure Autopilot on an eligible plan.

See [the connection guide](connector/README.md) for what runs locally and what Tau handles separately.

## Trust

The scripts read supplied files and print results without contacting job boards, sending messages or submitting applications. Generated links open only when you click them. **LinkedIn disallows software that automates site activity. Using Tau involves automation and carries a risk that LinkedIn may restrict your account.** The preview uses fictional jobs, scores and applications. Real employers are shown as illustrations and are not Tau customers.

See the [security policy](.github/SECURITY.md).

## Limits

LinkedIn's Remote selection uses the browser parameter `f_WT=2`, which can change or be dropped on a guest redirect. Check the filter after opening the link. Remotive and Working Nomads country browse pages cover the United States, Canada and the United Kingdom in this release. Refine roles and keywords yourself on those pages. Timezone notes guide review and do not filter board results. The eligibility check uses common English job-posting patterns and does not determine legal work authorization or calculate time overlap.

## FAQ

<details>
<summary>How do I use a remote jobs finder for the country where I live?</summary>

Enter places where you can work and the roles you want in the search brief. Open one row per location and verify any employer-specific condition in the posting.

</details>

<details>
<summary>Which LinkedIn job search filter finds remote jobs?</summary>

Choose Remote in LinkedIn's search filters. The generated link sets that filter and your work location. Confirm the active filter after opening it.

</details>

<details>
<summary>Where can I find legitimate remote job listings?</summary>

Start with known job boards, check the listing against the employer's careers site, and review the hiring region. The LinkedIn guide [Find remote jobs on LinkedIn](https://www.linkedin.com/help/linkedin/answer/a508610) links to resources for recognizing and reporting scams.

</details>

<details>
<summary>Does a remote job let me work from anywhere?</summary>

Read the posting for hiring countries, state or province restrictions and hours. If the language is unclear, confirm eligibility with the employer before relying on the remote label.

</details>

<details>
<summary>Can Tau apply to remote jobs on LinkedIn?</summary>

Tau finds matching LinkedIn Easy Apply jobs and can submit them from your account after approval. Optional Autopilot is available on Pro and Max. LinkedIn disallows site automation, so using Tau may lead to account restrictions.

</details>

## Sponsor <a href="https://get-tau.com">Tau</a>

Tau maintains these MIT-licensed skills. You can support the project by starring it or reporting changes to a job board's filters with a reproducible example.

## Contributing

Report stale board links or a missing posting pattern with synthetic data. Run the tests and include the actual output with a short expected result. See the [connection guide](connector/README.md) for scope.

[Contribution guide](.github/CONTRIBUTING.md) · [Code of conduct](.github/CODE_OF_CONDUCT.md) · [Changelog](.github/CHANGELOG.md)

## Related <a href="https://get-tau.com">Tau</a> repositories

- [Tau LinkedIn Job Search Skills](https://github.com/ArsenOria/tau-linkedin-job-search-skills) — Build more detailed LinkedIn search filters and revisit applications.
- [Tau Job Research Skills](https://github.com/ArsenOria/tau-job-research-skills) — Turn your search brief into job research and a shortlist.
- [Tau Job Search Websites Skills](https://github.com/ArsenOria/tau-job-search-websites-skills) — Choose job boards for your role and location.

## License

[MIT](LICENSE). See [NOTICE](NOTICE) for attribution and third-party notices.

---

<p align="center"><a href="https://get-tau.com">Tau</a></p>
