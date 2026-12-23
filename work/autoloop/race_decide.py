"""Apply the adoption rule (AUTOLOOP_PLAN.md section 2) to a race folder.

Adopt the challenger if, over the same seeds at equal time,
  sum(best scores) >= champion's sum + MARGIN (default 2), or
  the sums are equal and it found more distinct basins scoring >= 461.
Every best board must have passed the independent checker (summary.md has no mismatch).

Writes decision.json and decision.md in the race folder. Exit code 0 = adopt, 1 = reject,
3 = invalid race (missing runs, checker mismatch, unequal seeds).

Usage: py -3.13 race_decide.py RACE_DIR [--margin 2]
"""
import argparse
import json
import pathlib
import sys


def main():
    p = argparse.ArgumentParser()
    p.add_argument("race_dir")
    p.add_argument("--margin", type=int, default=2)
    a = p.parse_args()
    d = pathlib.Path(a.race_dir)
    rows = [json.loads(l) for l in (d / "results.jsonl").read_text(encoding="utf-8-sig").splitlines() if l.strip()]
    arms = {"CHAMP": {}, "CHAL": {}}
    for r in rows:
        if r["solver"] in arms:
            arms[r["solver"]][r["seed"]] = r
    problems = []
    if set(arms["CHAMP"]) != set(arms["CHAL"]) or not arms["CHAMP"]:
        problems.append("champion and challenger did not run on the same seeds")
    if "CHECKER MISMATCH" in (d / "summary.md").read_text(encoding="utf-8"):
        problems.append("a best board failed the independent checker")
    if any(r["best"] < 0 for v in arms.values() for r in v.values()):
        problems.append("a run produced no board")
    if any(r["elapsed"] > r["time_limit"] + 15 for v in arms.values() for r in v.values()):
        problems.append("a run overran its time limit by >15 s (PC sleep/standby?); rerun the race")
    seeds = sorted(arms["CHAMP"])

    def tot(arm, key):
        return sum(arms[arm][s].get(key, 0) for s in seeds)

    res = {"seeds": seeds, "margin": a.margin,
           "champion": {"best": [arms["CHAMP"][s]["best"] for s in seeds], "sum": tot("CHAMP", "best"),
                        "basins_ge461": tot("CHAMP", "basins_ge461")},
           "challenger": {"best": [arms["CHAL"][s]["best"] for s in seeds], "sum": tot("CHAL", "best"),
                          "basins_ge461": tot("CHAL", "basins_ge461")}}
    c, h = res["champion"], res["challenger"]
    if problems:
        res["decision"], res["reason"] = "invalid", "; ".join(problems)
    elif h["sum"] >= c["sum"] + a.margin:
        res["decision"], res["reason"] = "adopt", f"sum {h['sum']} >= {c['sum']} + {a.margin}"
    elif h["sum"] == c["sum"] and h["basins_ge461"] > c["basins_ge461"]:
        res["decision"], res["reason"] = "adopt", f"equal sum {h['sum']}, more basins >=461 ({h['basins_ge461']} vs {c['basins_ge461']})"
    else:
        res["decision"], res["reason"] = "reject", f"sum {h['sum']} vs champion {c['sum']} (needs +{a.margin}); basins >=461 {h['basins_ge461']} vs {c['basins_ge461']}"
    (d / "decision.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")
    md = [f"# Race decision: **{res['decision'].upper()}**", "", res["reason"], "",
          "| arm | " + " | ".join(f"seed {s}" for s in seeds) + " | sum | basins >=461 |",
          "|---|" + "---:|" * (len(seeds) + 2),
          "| champion | " + " | ".join(map(str, c["best"])) + f" | {c['sum']} | {c['basins_ge461']} |",
          "| challenger | " + " | ".join(map(str, h["best"])) + f" | {h['sum']} | {h['basins_ge461']} |"]
    (d / "decision.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))
    sys.exit({"adopt": 0, "reject": 1}.get(res["decision"], 3))


if __name__ == "__main__":
    main()
