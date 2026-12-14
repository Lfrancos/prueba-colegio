#!/usr/bin/env node
/**
 * Lists the remote branches that still hold work the base branch lacks, so
 * `/resume` can name every piece in flight, with or without a PR.
 *
 * "Ahead of the base" alone is not enough: GitHub squash-merges, so a merged
 * branch keeps commits the base never had. A branch counts only when merging
 * it into the base would change the base's tree. A branch that no longer
 * merges cleanly is kept and flagged, never hidden.
 *
 * Needs git 2.38 or newer (`merge-tree --write-tree`) and Node 18 or newer.
 * Run from the repository root after `git fetch origin --prune`:
 *
 *   node branches-in-flight.mjs [--base main] [--plans docs/plans] [--remote origin]
 *
 * Without --base it uses the remote's default branch. Exits 1 with the
 * reason when git cannot answer, so a failed scan never reads as "nothing
 * in flight".
 */
import { execFileSync } from "node:child_process";

function run(cwd, args) {
  try {
    const out = execFileSync("git", args, { cwd, encoding: "utf8", stdio: ["ignore", "pipe", "pipe"] });
    return { out: out.trim(), err: "", code: 0 };
  } catch (e) {
    return {
      out: (e.stdout ?? "").toString().trim(),
      err: ((e.stderr ?? "").toString().trim() || e.signal || e.message || "").toString().trim(),
      code: typeof e.status === "number" ? e.status : -1,
    };
  }
}

/** Runs a git command the scan cannot do without; a failure stops the scan. */
function must(cwd, args, what) {
  const result = run(cwd, args);
  if (result.code !== 0) {
    throw new Error(`branches-in-flight: ${what} failed (git ${args.join(" ")}): ${firstLine(result.err) || `exit ${result.code}`}`);
  }
  return result.out;
}

function lines(text) {
  return text.split("\n").map((l) => l.trim()).filter(Boolean);
}

function firstLine(text) {
  return lines(text)[0] ?? "";
}

function requireMergeTreeWriteTree(repoDir) {
  const version = must(repoDir, ["version"], "reading the git version");
  const match = version.match(/(\d+)\.(\d+)/);
  if (match && (Number(match[1]) < 2 || (Number(match[1]) === 2 && Number(match[2]) < 38))) {
    throw new Error(`branches-in-flight: needs git 2.38 or newer for merge-tree --write-tree; found "${version}"`);
  }
}

/** The remote's default branch, from `origin/HEAD`, else `main` or `master` if one exists. */
export function defaultBase(repoDir, remote = "origin") {
  const head = run(repoDir, ["symbolic-ref", "--short", `refs/remotes/${remote}/HEAD`]);
  if (head.code === 0 && head.out.startsWith(`${remote}/`)) return head.out.slice(remote.length + 1);
  for (const name of ["main", "master"]) {
    if (run(repoDir, ["rev-parse", "--verify", "--quiet", `refs/remotes/${remote}/${name}`]).code === 0) return name;
  }
  throw new Error(`branches-in-flight: cannot tell the base branch of ${remote}; pass --base <branch>`);
}

// A squash merge followed by later base edits to the same lines makes the
// branch conflict today although the base already has its work. Look for a
// base commit since the fork that already held all of it. The first such
// commit must change one of the branch's files, so only those commits are
// tried, oldest first.
function absorbedEarlier(repoDir, baseRef, ref, limit) {
  const forkPoint = run(repoDir, ["merge-base", baseRef, ref]).out;
  if (!forkPoint) return false;
  const files = lines(run(repoDir, ["diff", "--no-renames", "--name-only", forkPoint, ref]).out);
  if (files.length === 0) return false;
  const candidates = lines(
    run(repoDir, [
      "--literal-pathspecs",
      "log",
      "--first-parent",
      "--reverse",
      "--format=%H %T",
      `${forkPoint}..${baseRef}`,
      "--",
      ...files,
    ]).out,
  )
    .slice(0, limit)
    .map((line) => line.split(" "));
  return candidates.some(([commit, tree]) => {
    const merge = run(repoDir, ["merge-tree", "--write-tree", commit, ref]);
    return merge.code === 0 && firstLine(merge.out) === tree;
  });
}

/**
 * Returns { base, inFlight, inBase, looksMerged }.
 * - inFlight: branches holding work the base lacks.
 * - inBase: every commit is in the base's history, so deleting loses nothing.
 * - looksMerged: the base's tree already holds the branch's changes, but its
 *   commits are not in the base's history (a squash merge, or a change made
 *   and undone on the branch). Safe to delete only when the branch's PR merged.
 */
export function scanBranches(repoDir, options = {}) {
  const { remote = "origin", plans = "docs/plans", absorbedLimit = 300 } = options;
  requireMergeTreeWriteTree(repoDir);
  const base = options.base ?? defaultBase(repoDir, remote);
  const baseRef = `${remote}/${base}`;

  const baseTree = must(repoDir, ["rev-parse", "--verify", `${baseRef}^{tree}`], `finding ${baseRef}`);
  // Full ref names: a local branch called "origin/x" would make short names ambiguous.
  const prefix = `refs/remotes/${remote}/`;
  const refs = lines(
    must(repoDir, ["for-each-ref", "--sort=-committerdate", "--format=%(refname)", prefix], "listing remote branches"),
  ).filter((ref) => ref !== `${prefix}${base}` && ref !== `${prefix}HEAD`);

  const inFlight = [];
  const inBase = [];
  const looksMerged = [];
  for (const ref of refs) {
    const name = ref.slice(prefix.length);
    const ahead = Number(must(repoDir, ["rev-list", "--count", `${baseRef}..${ref}`], `counting ${name}`));
    if (!ahead) {
      inBase.push(name);
      continue;
    }

    // merge-tree exits 0 on a clean merge (first line is the merged tree),
    // 1 on conflicts, and anything else when it could not merge at all.
    const merge = run(repoDir, ["merge-tree", "--write-tree", baseRef, ref]);
    const conflicts = merge.code === 1;
    const error =
      merge.code !== 0 && !conflicts
        ? firstLine(merge.err).replace(/^(fatal|error): /, "") || `merge-tree exit ${merge.code}`
        : undefined;
    const mergedTree = firstLine(merge.out);
    if (
      (merge.code === 0 && mergedTree === baseTree) ||
      (conflicts && absorbedEarlier(repoDir, baseRef, ref, absorbedLimit))
    ) {
      looksMerged.push(name);
      continue;
    }

    const planDiff =
      merge.code === 0
        ? run(repoDir, ["diff", "--name-only", baseTree, mergedTree, "--", plans])
        : run(repoDir, ["diff", "--name-only", `${baseRef}...${ref}`, "--", plans]);
    const [lastDate, ...subject] = run(repoDir, ["log", "-1", "--format=%cs %s", ref]).out.split(" ");

    inFlight.push({
      branch: name,
      ahead,
      lastDate,
      lastSubject: subject.join(" "),
      conflicts,
      ...(error ? { error } : {}),
      planFiles: lines(planDiff.out),
    });
  }
  return { base, inFlight, inBase, looksMerged };
}

function shellQuote(name) {
  return `'${name.replace(/'/g, `'\\''`)}'`;
}

export function formatLeftovers(scan, remote = "origin") {
  const out = [];
  if (scan.inBase.length) {
    out.push(`Every commit already in ${scan.base} (${scan.inBase.length}): ${scan.inBase.join(", ")}`);
    out.push(`Delete with: git push ${remote} --delete ${scan.inBase.map(shellQuote).join(" ")}`);
  }
  if (scan.looksMerged.length) {
    out.push(
      `${scan.base} holds their changes; delete only if the branch's PR merged (${scan.looksMerged.length}): ${scan.looksMerged.join(", ")}`,
    );
  }
  return out.join("\n");
}

export function formatBranches(scan) {
  if (scan.inFlight.length === 0) return `No branch is ahead of ${scan.base} with work ${scan.base} lacks.`;
  return scan.inFlight
    .map((b) => {
      const flag = b.error
        ? `  [could not compare with ${scan.base}: ${b.error}]`
        : b.conflicts
          ? `  [conflicts with ${scan.base}]`
          : "";
      const head = `${b.branch}  +${b.ahead}  ${b.lastDate}  ${b.lastSubject}${flag}`;
      return b.planFiles.length ? `${head}\n  plans: ${b.planFiles.join(", ")}` : head;
    })
    .join("\n");
}

function parseArgs(argv) {
  const options = {};
  for (let i = 0; i < argv.length; i += 1) {
    const key = argv[i];
    if (!["--base", "--plans", "--remote"].includes(key) || argv[i + 1] === undefined) {
      throw new Error(`branches-in-flight: unknown or incomplete argument "${key}". Use --base, --plans, --remote.`);
    }
    options[key.slice(2)] = argv[i + 1];
    i += 1;
  }
  return options;
}

const isMain = process.argv[1] && import.meta.url.endsWith(process.argv[1].replace(/\\/g, "/").split("/").pop());
if (isMain) {
  try {
    const options = parseArgs(process.argv.slice(2));
    const scan = scanBranches(process.cwd(), options);
    console.log(formatBranches(scan));
    const leftovers = formatLeftovers(scan, options.remote);
    if (leftovers) console.log(`\n${leftovers}`);
  } catch (error) {
    console.error(error instanceof Error ? error.message : String(error));
    process.exit(1);
  }
}
