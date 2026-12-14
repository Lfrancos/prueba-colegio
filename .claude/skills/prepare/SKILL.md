---
name: prepare
description: Walk the owner, step by step, through everything Claude needs to work alone - GitHub access from every place Claude runs (the computer, the cloud, a second GitHub account or organization that owns the repository), a development database separate from the real one, a test user, a safe place to run the app, and a production approval gate so changes to the real database's structure need only the owner's go from his phone. Claude does every step it can do itself and asks the owner only for what needs their hands (creating an account, pressing "install", pasting a key where Claude cannot see it), checking after each step that it worked. Use when the user runs /prepare, when setup or drive finds a readiness item missing, when a step fails for lack of access, or when the owner says "help me set up the test database" or "Claude can't reach my repository".
---

# Prepare

Setup finds what is missing; this skill closes it, with the owner, one
step at a time. Its purpose is that the owner stops being the
bottleneck: nothing is left for them that Claude could have done, and
nothing they must do is left vague.

**Who you are talking to.** The owner is not a programmer. Follow the
adapter's "Talking to the owner" line: everyday words, the owner's
language, no paths or commands unless they ask. Say what each thing is
for before asking them to do anything.

## 0. Read and check, without asking

Read `AGENTS.md`, its `## Workflow Adapter`, the `### Ready for /drive`
lines and `docs/plans/drive-readiness.md` if it exists. Then check each
item yourself; the adapter's line is a claim, the check is the fact.

**1. GitHub access, from here.**
- The repository has a GitHub remote (`git remote -v`), and which
  account or organization owns it (the part before the repository name).
- `gh` is installed and logged in, and the logged-in user can push:
  `gh api repos/<owner>/<repo> --jq .permissions` shows `push: true`.
- A dry run of a push works: `git push --dry-run origin HEAD`.
- In a cloud session: the session's own GitHub access reaches this
  repository (a fetch and a push dry run work). When the repository
  belongs to a different account or organization from the owner's
  personal one (the "second account" case), the Claude GitHub App must
  be installed on that account too, with this repository selected. A
  refusal that names the app or the organization is this case.
- Actions in GitHub the workflow needs: open a pull request and merge
  it. If branch protection asks for a human review, say so: it is a
  choice, not a fault.

**2. A development database, separate from the real one.**
- Which database the product uses (from the code: client libraries,
  env variable names, schema or migration folders), and which service
  hosts it (Supabase, Neon, PlanetScale, Firebase, a Postgres URL...).
- Whether a second one exists: a second env file, env names with
  `DEV`/`TEST`/`STAGING`, a local database (Docker, `supabase start`),
  database branching, or a project named `-dev` in the service when the
  session has a tool for it (a connector or CLI already logged in).
- Where each place Claude runs gets its database settings from: the
  local env file (names only, never values), the cloud session's
  environment, preview deployments (the hosting's env variables for
  "Preview"), and CI secrets. Compare only the non-secret part, the
  URL's host or the project id, never a key or password: two places
  pointing at the same project are one database.
- Never print, copy or open a secret value. Read names; compare hosts.

**3. A test user** to log in with, that is not the owner's own account.

**4. A safe place to run the app**: a local dev server on the
development database, or preview deployments that use it.

**5. A production approval gate**, when the product changes its
database's structure (migrations, a schema push) and nothing applies
those changes on production when a pull request merges. Without one,
every such change stops until the owner runs a command on his computer.
The gate is a CI job that Claude starts after the owner approves: a
GitHub Actions workflow whose applying job runs in an environment that
accepts the base branch only and holds the only copy of a production
key, for a database user that can change data but not administer the
database. Only the base branch's code runs; from the piece's branch it
takes the schema or migration files alone, at a pinned commit. Where
the plan offers required reviewers on environments (public
repositories, or GitHub Enterprise for private ones), the owner is the
reviewer and GitHub waits for his tap; otherwise his written "go" in
the chat is the approval, and Claude never starts it without one. Its first job, with no key, refuses a change
that removes or rewrites anything and shows what will change. Ready
when the adapter's "Production approval gate" line names it and the
environment exists.

Write down, for each item: ready (with the proof), missing, or "ready
here but not in the cloud" (or the other way round).

## 1. Tell the owner where things stand

One short message: what is ready, what is missing, and for each missing
item one sentence on what it is for. Then the plan: the order you will
go in (access first, then the database, then the test user, then the
place to run the app, then the production approval gate), and how many steps need their hands.

If everything is ready, say so, update the adapter lines (step 4), and
stop.

## 2. Close each gap, one at a time

For each missing item, in order:

1. **Do everything you can yourself first.** Use the tools this session
   has: `gh`, a database or hosting connector already logged in, the
   service's CLI, files in the repository. Creating files, writing a
   seed script with invented data, running migrations on the new
   development database, adding env variable *names* to `.env.example`,
   writing the setup notes: all yours.
2. **Then give the owner only what needs their hands**, as numbered
   steps they can follow on their phone: where to go (the exact page or
   button), what to press, what they will see when it worked. One item
   per message. Say why Claude cannot do it ("this needs your password",
   "only the account owner can approve this").
3. **Secrets never pass through the chat.** When a key or password is
   needed, tell the owner where to paste it so Claude never sees it:
   the env file on their computer, the cloud environment's secret
   settings, the hosting's env variables, GitHub's repository secrets.
   If they paste one in the chat anyway, tell them to rotate it and
   do not use it.
4. **Check that it worked** before moving on: run the check from step 0
   again. Say "done, that works" or what still fails, in plain words.

### The usual steps, by item

Adapt these to what the code and the services show; never invent a
service the project does not use.

**GitHub access from a second account or organization.**
- On the computer: `gh auth login` with the account that can push to
  this repository, or the owner adds their own account as a
  collaborator (Settings → Collaborators) or to the organization.
- In the cloud: the owner connects GitHub to Claude, then installs the
  Claude GitHub App on the account that owns the repository (the
  organization, not only the personal account), choosing this
  repository. If they are not an owner of that organization, the
  message to send to whoever is, ready to copy.
- Then start a new cloud session on the repository and check again.

**A development database (Supabase as the example; same idea
elsewhere).**
- Recommend a second, free project named `<product>-dev` in the same
  service, or the service's branching if the project already uses it.
  The owner creates it (it needs their account) and tells Claude when
  it is there.
- Claude applies the schema to it: the project's migrations, or the
  schema read from the code, through the connector or CLI. Never
  through the real database.
- Claude writes a seed script with invented data (no real names,
  emails or documents) and runs it on the development database only.
- The owner pastes the development keys in each place Claude runs:
  the local env file (`.env.local` or what the project uses), the
  cloud environment's secrets, and the hosting's Preview env variables.
  Production keys stay only in Production.
- Claude checks that the app, started locally or as a preview, answers
  and shows the invented data, not the real data.

**A test user.** Claude creates it in the development database (the
seed script or the app's sign-up), with an invented email, and writes
where the login lives (an env name, never the value in a file).

**A safe place to run the app.** The local dev server pointed at the
development database, or preview deployments with Preview env
variables. Claude records how to start it and its URL.

**A production approval gate.** Claude writes the workflow, its checks
and their tests, and publishes them in a pull request the owner says
"merge" to. A workflow can be started only once it is on the base
branch, so this pull request merges before the first change that needs
it. The workflow must hold all of these; each one closed a real hole
the first time (Juggle, D-097):

- **Only the base branch's code runs.** Check out the base branch for
  the workflow, the package files and the checks. From the piece's
  branch take the schema or migration files alone. Running the branch's
  code would let a branch install scripts or weaken the check it is
  judged by, with the production key in reach.
- **Pin the commit.** The first job resolves the branch's newest commit,
  shows it in the run's summary, and the applying job uses that commit.
  Otherwise a push made while the owner decides is applied unseen.
- **Refuse any ref but the base branch**, in the workflow itself, and
  limit the environment to it (deployment branches), so an edited copy
  of the workflow on another branch cannot reach the key.
- **The key reaches only the steps that need it**: set it on those
  steps, never on the job, so installing packages never sees it.
- **The check compares storage, not only names and types.** It refuses
  a removed table or field, a changed type (optional to required, list
  to single), and a changed mapping to where data is stored (Prisma's
  `@map`, `@@map`, `@db.*`; a migration that renames or drops). A block
  it cannot read refuses the whole change instead of being skipped.
- **Never an option that accepts data loss**, so the tool stops instead
  of dropping anything; and a check that the key names the production
  database and nothing else.
- **The reason shows as plain text** (a code fence in the summary), with
  the owner's go quoted.

The owner, once, one screen at a time (ask for a screenshot when a step
does not match what he sees):
1. In the database service, a new user that can read and write the
   production database only. Never the owner's admin user, never the
   development database's user.
2. In GitHub, Settings → Environments → New environment: deployment
   branches limited to the base branch, and the production key as an
   environment secret. **Required reviewers** appears only on public
   repositories or GitHub Enterprise; on a private repository without
   it the page shows no such section, and that is expected: his
   written "go" is the approval.
3. Claude merges the gate's pull request on his go, then checks it on
   the first real change and tells him the result.

From then on each change asks him for one "go" (or one tap where GitHub
offers it), with what it adds and why, and never his computer.

## 3. When the owner does not want a separate database

It is their call. Say it once, plainly, with the option picker:

- **Set up the development database (recommended).** A copy to break
  things in; their customers' data is never at risk.
- **Work on the project's real database, at my own risk.** Claude can
  do it. What could go wrong: a test can leave rows their users see, and
  a mistake in a change can damage real data. What Claude does to
  avoid it: it only reads and adds rows clearly marked as tests, never
  changes or deletes existing data, never changes the structure of the
  database without asking first in that plan's interview, and removes
  its own test rows when it finishes.
- **Not now.** Claude keeps building, and stops before publishing
  anything it could not test.

Record the answer in the adapter (step 4) as a dated line in the
owner's words. That line is the only thing that lets any step use the
real database: never assume it from silence.

## 4. Write it down

- Update the adapter's `### Ready for /drive` lines and the "Real-app
  checks" line: how to start the app, its URL, which database it uses
  (name the development project, never a key), how to log in.
- Set the adapter's "Test database" line to `separate: <name>`,
  `real database, own risk: accepted by <owner> on <date>`, or
  `missing`.
- Tick or update `docs/plans/drive-readiness.md`; when every item is
  ready, move it to `docs/plans/done/` and its row to Done.
- Commit on a `docs/prepare` branch (`docs(workflow): prepare <items>`),
  and publish it the way setup publishes its own change: push, open the
  pull request, merge when checks pass. These are documents only.

Final message: what is ready now, anything still missing with the one
thing the owner must do, and the next step (`/drive` or `/resume` in a
new chat).

## Rules

- Never print, store or ask for a secret value in the chat.
- Never write to the real database. The development database is the
  only one this skill runs migrations or seeds on.
- Never change the owner's accounts, billing or GitHub settings
  yourself: give the steps.
- One item per message to the owner. Check each one before the next.
