import heapq
import io
import json
import sys

PROVIDERS = {"github", "gitlab"}
MODES = {"auto", "native", "synthetic"}
NATIVE_POLICIES = {"required", "enabled", "unavailable", "unknown"}
ITEM_STATES = {"ready", "pending", "queued", "blocked", "failed", "closed", "merged"}
CANDIDATE_RESULTS = {"pass", "fail", "pending"}
TOP_LEVEL_KEYS = {"provider", "target", "base_oid", "mode", "native", "items"}
ITEM_KEYS = {"id", "head_oid", "depends_on", "state"}
ITEM_OPTIONAL_KEYS = {"candidate"}
CANDIDATE_KEYS = {"base_oid", "head_oid", "tree_oid", "result"}
SHA_LENGTHS = {40, 64}
HEX_CHARS = set("0123456789abcdef")
PATH_CHARS = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.-_")
USAGE = "usage: python3 scripts/merge-queue.py [--self-check] < input.json\n"


class MalformedInput(ValueError):
    pass


def fail(message):
    raise MalformedInput(message)


def valid_sha(value):
    return isinstance(value, str) and len(value) in SHA_LENGTHS and all(ch in HEX_CHARS for ch in value)


def check_keys(obj, required, optional, label):
    keys = set(obj)
    missing = required - keys
    if missing:
        fail(label + " missing fields: " + ", ".join(sorted(missing)))
    extra = keys - required - optional
    if extra:
        fail(label + " unknown fields: " + ", ".join(sorted(extra)))


def valid_branch(branch):
    return not (
        not branch
        or branch == "@"
        or branch[0] == "-"
        or branch[-1] in "/."
        or ".." in branch
        or "//" in branch
        or "@{" in branch
        or any(ch in " ~^:?*[\\" or ord(ch) < 32 or ord(ch) == 127 for ch in branch)
        or any(not part or part[0] == "." or part.endswith(".lock") for part in branch.split("/"))
    )


def check_target(value, provider):
    if not isinstance(value, str) or not value:
        fail("target must be a non-empty string")
    if "://" in value or ":" not in value:
        fail("target must have the form host/owner/repo:branch")
    path, branch = value.rsplit(":", 1)
    if any(ch.isspace() or ord(ch) < 32 or ord(ch) == 127 for ch in path):
        fail("target contains whitespace or control characters")
    parts = path.split("/")
    if len(parts) < 3 or any(not part or part in {".", ".."} for part in parts):
        fail("target must have the form host/owner/repo:branch")
    host = parts[0]
    if ":" in host:
        host, port = host.split(":", 1)
        if not host or len(port) > 5 or not port.isascii() or not port.isdigit() or not 1 <= int(port) <= 65535:
            fail("target host port is invalid")
    if not host or host in {".", ".."} or any(ch not in PATH_CHARS for ch in host):
        fail("target contains invalid path characters")
    if any(any(ch not in PATH_CHARS for ch in part) for part in parts[1:]):
        fail("target contains invalid path characters")
    known_provider = {"github.com": "github", "gitlab.com": "gitlab"}.get(host.lower())
    if known_provider is not None and known_provider != provider:
        fail("target host does not match provider")
    if provider == "github" and len(parts) != 3:
        fail("target project path is incompatible with provider")
    if not valid_branch(branch):
        fail("target branch is invalid")


def validate_candidate(candidate, label):
    if not isinstance(candidate, dict):
        fail(label + ".candidate must be an object")
    check_keys(candidate, CANDIDATE_KEYS, set(), label + ".candidate")
    for field in ("base_oid", "head_oid", "tree_oid"):
        if not valid_sha(candidate[field]):
            fail(label + ".candidate." + field + " must be a full SHA")
    if not isinstance(candidate["result"], str) or candidate["result"] not in CANDIDATE_RESULTS:
        fail(label + ".candidate.result is invalid")


def validate_item(item, index, seen_ids):
    label = "items[" + str(index) + "]"
    if not isinstance(item, dict):
        fail(label + " must be an object")
    check_keys(item, ITEM_KEYS, ITEM_OPTIONAL_KEYS, label)
    if type(item["id"]) is not int or item["id"] <= 0:
        fail(label + ".id must be a positive integer")
    if item["id"] in seen_ids:
        fail("duplicate item id: " + str(item["id"]))
    seen_ids.add(item["id"])
    if not valid_sha(item["head_oid"]):
        fail(label + ".head_oid must be a full SHA")
    depends_on = item["depends_on"]
    if not isinstance(depends_on, list):
        fail(label + ".depends_on must be a list")
    seen_deps = set()
    for dep in depends_on:
        if type(dep) is not int or dep <= 0:
            fail(label + ".depends_on entries must be positive integers")
        if dep in seen_deps:
            fail(label + ".depends_on contains duplicate id: " + str(dep))
        seen_deps.add(dep)
    if not isinstance(item["state"], str) or item["state"] not in ITEM_STATES:
        fail(label + ".state is invalid")
    if "candidate" in item:
        validate_candidate(item["candidate"], label)


def validate(payload):
    if not isinstance(payload, dict):
        fail("input must be one JSON object")
    check_keys(payload, TOP_LEVEL_KEYS, set(), "input")
    if not isinstance(payload["provider"], str) or payload["provider"] not in PROVIDERS:
        fail("provider must be github or gitlab")
    if not isinstance(payload["mode"], str) or payload["mode"] not in MODES:
        fail("mode must be auto, native, or synthetic")
    if not isinstance(payload["native"], str) or payload["native"] not in NATIVE_POLICIES:
        fail("native must be required, enabled, unavailable, or unknown")
    if not valid_sha(payload["base_oid"]):
        fail("base_oid must be a full SHA")
    check_target(payload["target"], payload["provider"])
    items = payload["items"]
    if not isinstance(items, list):
        fail("items must be a list")
    seen_ids = set()
    for index, item in enumerate(items):
        validate_item(item, index, seen_ids)
    for item in items:
        for dep in item["depends_on"]:
            if dep not in seen_ids:
                fail("item " + str(item["id"]) + " depends on missing id: " + str(dep))


def pinned_order(items):
    index_by_id = {item["id"]: index for index, item in enumerate(items)}
    indegree = {item["id"]: len(item["depends_on"]) for item in items}
    dependents = {item["id"]: [] for item in items}
    for item in items:
        for dep in item["depends_on"]:
            dependents[dep].append(item["id"])
    ready = [index_by_id[item["id"]] for item in items if indegree[item["id"]] == 0]
    heapq.heapify(ready)
    ordered = []
    while ready:
        item = items[heapq.heappop(ready)]
        ordered.append(item)
        for dependent_id in dependents[item["id"]]:
            indegree[dependent_id] -= 1
            if indegree[dependent_id] == 0:
                heapq.heappush(ready, index_by_id[dependent_id])
    if len(ordered) != len(items):
        fail("depends_on contains a cycle")
    return ordered


def resolve_mode(mode, native):
    if mode == "auto":
        if native in {"required", "enabled"}:
            return "native", None
        if native == "unavailable":
            return "synthetic", None
        return None, "native-policy-unknown"
    if mode == "native":
        if native in {"required", "enabled"}:
            return "native", None
        if native == "unavailable":
            return None, "native-unavailable"
        return None, "native-policy-unknown"
    if native == "required":
        return None, "synthetic-bypasses-required-native"
    if native == "unknown":
        return None, "native-policy-unknown"
    return "synthetic", None


def find_candidate(ordered, by_id):
    fallback_item = None
    fallback_reason = None
    selected = None
    for item in ordered:
        state = item["state"]
        if state == "merged":
            continue
        if state in {"closed", "failed", "blocked"}:
            if fallback_item is None:
                fallback_item = item
                fallback_reason = "item-" + state
            continue
        ancestors = set()
        stack = list(item["depends_on"])
        while stack:
            dep_id = stack.pop()
            if dep_id in ancestors:
                continue
            ancestors.add(dep_id)
            stack.extend(by_id[dep_id]["depends_on"])
        unsatisfied = [dep["id"] for dep in ordered if dep["id"] in ancestors and dep["state"] != "merged"]
        if unsatisfied:
            if fallback_item is None:
                dep_state = by_id[unsatisfied[0]]["state"]
                fallback_reason = {
                    "closed": "dependency-closed",
                    "failed": "dependency-failed",
                    "blocked": "dependency-blocked",
                }.get(dep_state, "dependency-unresolved")
                fallback_item = item
            continue
        selected = item
        break
    return selected, fallback_item, fallback_reason


def native_outcome(selected):
    if selected["state"] == "ready":
        return "preview-enqueue", "ready-for-native-enqueue", None
    if selected["state"] == "queued":
        return "wait", "already-queued", None
    return "wait", "state-pending", None


def synthetic_outcome(selected, base_oid):
    if selected["state"] == "queued":
        return "wait", "already-queued", None
    if selected["state"] == "pending":
        return "wait", "state-pending", None
    candidate = selected.get("candidate")
    if candidate is None:
        return "prepare", "candidate-absent", None
    if candidate["base_oid"] != base_oid or candidate["head_oid"] != selected["head_oid"]:
        return "prepare", "candidate-stale", None
    if candidate["result"] == "pending":
        return "wait", "candidate-pending", None
    if candidate["result"] == "fail":
        return "blocked", "candidate-failed", None
    return "preview-merge", "fresh-candidate-pass", candidate["tree_oid"]


def decide(payload):
    items = payload["items"]
    ordered = pinned_order(items)
    by_id = {item["id"]: item for item in items}
    target = payload["target"]
    base_oid = payload["base_oid"]
    effective_mode, hold_reason = resolve_mode(payload["mode"], payload["native"])
    mode = effective_mode
    decision = None
    reason = None
    item_id = None
    head_oid = None
    tree_oid = None
    if not items:
        decision, reason = "empty", "no-items"
    elif all(item["state"] == "merged" for item in items):
        decision, reason = "complete", "all-items-merged"
    else:
        fresh_pending = []
        for item in ordered:
            candidate = item.get("candidate")
            if (
                item["state"] not in {"merged", "closed", "failed"}
                and candidate is not None
                and candidate["result"] == "pending"
                and candidate["base_oid"] == base_oid
                and candidate["head_oid"] == item["head_oid"]
            ):
                fresh_pending.append(item)
        queued_items = [item for item in ordered if item["state"] == "queued"]
        if len(fresh_pending) > 1:
            decision, reason, tree_oid = "blocked", "multiple-active-candidates", None
            item_id, head_oid = fresh_pending[0]["id"], fresh_pending[0]["head_oid"]
        elif queued_items:
            decision, reason, tree_oid = "wait", "already-queued", None
            item_id, head_oid = queued_items[0]["id"], queued_items[0]["head_oid"]
        elif len(fresh_pending) == 1:
            decision, reason, tree_oid = "wait", "candidate-pending", None
            item_id, head_oid = fresh_pending[0]["id"], fresh_pending[0]["head_oid"]
        elif hold_reason is not None:
            decision, reason = "blocked", hold_reason
        else:
            selected, fallback_item, fallback_reason = find_candidate(ordered, by_id)
            if selected is None:
                if fallback_item is not None:
                    decision, reason = "blocked", fallback_reason
                    item_id, head_oid = fallback_item["id"], fallback_item["head_oid"]
                else:
                    decision, reason = "complete", "all-items-merged"
            else:
                if effective_mode == "native":
                    decision, reason, tree_oid = native_outcome(selected)
                else:
                    decision, reason, tree_oid = synthetic_outcome(selected, base_oid)
                item_id, head_oid = selected["id"], selected["head_oid"]
    return {"mode": mode, "decision": decision, "reason": reason, "item_id": item_id, "provider": payload["provider"], "target": target, "base_oid": base_oid, "head_oid": head_oid, "tree_oid": tree_oid}


def object_without_duplicates(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            fail("duplicate JSON key: " + key)
        obj[key] = value
    return obj


def run_self_check(stdout, stderr):
    base_oid = "f" * 40
    tree_oid = "e" * 40

    def item_head(item_id):
        return format(item_id, "040x")

    def make_item(item_id, state="ready", depends_on=(), candidate=None, head_oid=None):
        item = {
            "id": item_id,
            "head_oid": item_head(item_id) if head_oid is None else head_oid,
            "depends_on": list(depends_on),
            "state": state,
        }
        if candidate is not None:
            item["candidate"] = candidate
        return item

    def make_candidate(item_id, result="pass", cand_base=None, cand_head=None, cand_tree=None):
        return {
            "base_oid": base_oid if cand_base is None else cand_base,
            "head_oid": item_head(item_id) if cand_head is None else cand_head,
            "tree_oid": tree_oid if cand_tree is None else cand_tree,
            "result": result,
        }

    def make_payload(items, provider="github", target="github.com/acme/widgets:main", mode="synthetic", native="unavailable", payload_base=None):
        return {
            "provider": provider,
            "target": target,
            "base_oid": base_oid if payload_base is None else payload_base,
            "mode": mode,
            "native": native,
            "items": items,
        }

    cases = [
        ("normal-prepare", make_payload([make_item(1)]), 0, {"mode": "synthetic", "provider": "github", "decision": "prepare", "reason": "candidate-absent", "item_id": 1, "head_oid": item_head(1), "tree_oid": None}),
        ("native-preview-enqueue", make_payload([make_item(1)], mode="native", native="required"), 0, {"mode": "native", "decision": "preview-enqueue", "reason": "ready-for-native-enqueue", "item_id": 1, "head_oid": item_head(1), "tree_oid": None}),
        ("native-queued-waits", make_payload([make_item(1, state="queued"), make_item(2)], mode="native", native="enabled"), 0, {"mode": "native", "decision": "wait", "reason": "already-queued", "item_id": 1, "head_oid": item_head(1)}),
        ("synthetic-queued-waits", make_payload([make_item(1, state="queued", candidate=make_candidate(1))]), 0, {"mode": "synthetic", "decision": "wait", "reason": "already-queued", "item_id": 1, "tree_oid": None}),
        ("fresh-pass-preview-merge", make_payload([make_item(1, candidate=make_candidate(1))]), 0, {"mode": "synthetic", "decision": "preview-merge", "reason": "fresh-candidate-pass", "item_id": 1, "head_oid": item_head(1), "tree_oid": tree_oid}),
        ("candidate-pending-waits", make_payload([make_item(1, candidate=make_candidate(1, result="pending"))]), 0, {"decision": "wait", "reason": "candidate-pending", "item_id": 1, "tree_oid": None}),
        ("candidate-failed-blocks", make_payload([make_item(1, candidate=make_candidate(1, result="fail"))]), 0, {"decision": "blocked", "reason": "candidate-failed", "item_id": 1}),
        ("stale-base-prepares", make_payload([make_item(1, candidate=make_candidate(1, cand_base="d" * 40))]), 0, {"decision": "prepare", "reason": "candidate-stale", "item_id": 1}),
        ("stale-head-prepares", make_payload([make_item(1, candidate=make_candidate(1, cand_head=item_head(99)))]), 0, {"decision": "prepare", "reason": "candidate-stale", "item_id": 1}),
        ("conflicting-synthetic-required", make_payload([make_item(1)], mode="synthetic", native="required"), 0, {"mode": None, "decision": "blocked", "reason": "synthetic-bypasses-required-native", "item_id": None, "head_oid": None}),
        ("explicit-native-unavailable", make_payload([make_item(1)], mode="native", native="unavailable"), 0, {"mode": None, "decision": "blocked", "reason": "native-unavailable", "item_id": None}),
        ("auto-unknown-holds", make_payload([make_item(1)], mode="auto", native="unknown"), 0, {"mode": None, "decision": "blocked", "reason": "native-policy-unknown", "item_id": None}),
        ("auto-unavailable-synthetic", make_payload([make_item(1)], mode="auto", native="unavailable"), 0, {"mode": "synthetic", "decision": "prepare", "reason": "candidate-absent", "item_id": 1}),
        ("auto-required-native", make_payload([make_item(1)], mode="auto", native="required"), 0, {"mode": "native", "decision": "preview-enqueue", "item_id": 1}),
        ("dependency-before-user-order", make_payload([make_item(2, depends_on=[1]), make_item(1)]), 0, {"decision": "prepare", "reason": "candidate-absent", "item_id": 1}),
        ("user-order-independent-roots", make_payload([make_item(2), make_item(1)]), 0, {"decision": "prepare", "item_id": 2, "head_oid": item_head(2)}),
        ("partial-progress", make_payload([make_item(1, state="merged"), make_item(2, depends_on=[1], candidate=make_candidate(2))]), 0, {"decision": "preview-merge", "item_id": 2, "tree_oid": tree_oid}),
        ("skipped-parent-independent-continues", make_payload([make_item(1, state="failed"), make_item(2, depends_on=[1]), make_item(3)]), 0, {"decision": "prepare", "reason": "candidate-absent", "item_id": 3, "head_oid": item_head(3)}),
        ("closed-parent-blocks-dependent", make_payload([make_item(1, state="closed"), make_item(2, depends_on=[1])]), 0, {"decision": "blocked", "reason": "item-closed", "item_id": 1}),
        ("pending-state-waits", make_payload([make_item(1, state="pending"), make_item(2)]), 0, {"decision": "wait", "reason": "state-pending", "item_id": 1}),
        ("empty-list", make_payload([], mode="auto", native="required"), 0, {"mode": "native", "decision": "empty", "reason": "no-items", "item_id": None, "head_oid": None, "tree_oid": None}),
        ("all-merged-complete", make_payload([make_item(1, state="merged"), make_item(2, state="merged", depends_on=[1])]), 0, {"decision": "complete", "reason": "all-items-merged", "item_id": None}),
        ("same-ids-first-target", make_payload([make_item(1)], target="github.com/acme/widgets:main"), 0, {"decision": "prepare", "item_id": 1, "target": "github.com/acme/widgets:main"}),
        ("same-ids-second-target", make_payload([make_item(1)], provider="gitlab", target="gitlab.example.com/group/sub/widgets:release/1.0"), 0, {"decision": "prepare", "item_id": 1, "target": "gitlab.example.com/group/sub/widgets:release/1.0"}),
        ("malformed-candidate-missing-tree", make_payload([make_item(1, candidate={"base_oid": base_oid, "head_oid": item_head(1), "result": "pass"})]), 2, None),
        ("malformed-candidate-short-tree", make_payload([make_item(1, candidate=make_candidate(1, cand_tree="abc"))]), 2, None),
        ("malformed-duplicate-id", make_payload([make_item(1), make_item(1)]), 2, None),
        ("malformed-missing-dependency", make_payload([make_item(2, depends_on=[99])]), 2, None),
        ("malformed-cycle", make_payload([make_item(1, depends_on=[2]), make_item(2, depends_on=[1])]), 2, None),
        ("malformed-target", make_payload([make_item(1)], target="widgets:main"), 2, None),
        ("malformed-short-head", make_payload([make_item(1, head_oid="abc")]), 2, None),
        ("synthetic-pending-elsewhere-waits", make_payload([make_item(1), make_item(2, candidate=make_candidate(2, result="pending"))]), 0, {"decision": "wait", "reason": "candidate-pending", "item_id": 2, "head_oid": item_head(2), "tree_oid": None}),
        ("synthetic-stale-pending-elsewhere-prepares", make_payload([make_item(1), make_item(2, candidate=make_candidate(2, result="pending", cand_base="d" * 40))]), 0, {"decision": "prepare", "reason": "candidate-absent", "item_id": 1}),
        ("synthetic-multiple-pending-blocks", make_payload([make_item(1, candidate=make_candidate(1, result="pending")), make_item(2, candidate=make_candidate(2, result="pending"))]), 0, {"decision": "blocked", "reason": "multiple-active-candidates", "item_id": 1, "tree_oid": None}),
        ("synthetic-pass-held-by-pending-elsewhere", make_payload([make_item(1, candidate=make_candidate(1)), make_item(2, candidate=make_candidate(2, result="pending"))]), 0, {"decision": "wait", "reason": "candidate-pending", "item_id": 2, "tree_oid": None}),
        ("synthetic-queued-elsewhere-waits", make_payload([make_item(1), make_item(2, state="queued")]), 0, {"decision": "wait", "reason": "already-queued", "item_id": 2}),
        ("native-queued-elsewhere-waits", make_payload([make_item(1), make_item(2, state="queued")], mode="native", native="enabled"), 0, {"decision": "wait", "reason": "already-queued", "item_id": 2}),
        ("provider-host-mismatch", make_payload([make_item(1)], provider="github", target="gitlab.com/group/project:main", mode="native", native="enabled"), 2, None),
        ("provider-host-mismatch-reverse", make_payload([make_item(1)], provider="gitlab", target="github.com/acme/widgets:main", mode="native", native="required"), 2, None),
        ("github-nested-path-mismatch", make_payload([make_item(1)], target="github.com/group/sub/widgets:main"), 2, None),
        ("gitlab-host-port-valid", make_payload([make_item(1)], provider="gitlab", target="gitlab.example.com:8443/group/project:main"), 0, {"decision": "prepare", "item_id": 1, "provider": "gitlab", "target": "gitlab.example.com:8443/group/project:main"}),
        ("branch-plus-valid", make_payload([make_item(1)], target="github.com/acme/widgets:release+hotfix"), 0, {"decision": "prepare", "item_id": 1, "target": "github.com/acme/widgets:release+hotfix"}),
        ("branch-leading-dot-component-invalid", make_payload([make_item(1)], target="github.com/acme/widgets:release/.hidden"), 2, None),
        ("branch-lock-suffix-invalid", make_payload([make_item(1)], target="github.com/acme/widgets:main.lock"), 2, None),
        ("deeply-nested-json", "[" * 5000 + "]" * 5000, 2, None),
        ("oversized-json-integer", '{"provider":' + "9" * 5000 + ',"target":"github.com/acme/widgets:main","base_oid":"' + base_oid + '","mode":"synthetic","native":"unavailable","items":[]}', 2, None),
        ("native-pending-elsewhere-waits", make_payload([make_item(1), make_item(2, candidate=make_candidate(2, result="pending"))], mode="native", native="enabled"), 0, {"mode": "native", "decision": "wait", "reason": "candidate-pending", "item_id": 2, "head_oid": item_head(2), "tree_oid": None}),
        ("synthetic-blocked-pending-elsewhere-waits", make_payload([make_item(1), make_item(2, state="blocked", candidate=make_candidate(2, result="pending"))]), 0, {"decision": "wait", "reason": "candidate-pending", "item_id": 2, "head_oid": item_head(2), "tree_oid": None}),
        ("native-multiple-pending-blocks", make_payload([make_item(1, candidate=make_candidate(1, result="pending")), make_item(2, candidate=make_candidate(2, result="pending"))], mode="native", native="enabled"), 0, {"mode": "native", "decision": "blocked", "reason": "multiple-active-candidates", "item_id": 1, "tree_oid": None}),
        ("pending-elsewhere-overrides-candidate-failed", make_payload([make_item(1, candidate=make_candidate(1, result="fail")), make_item(2, candidate=make_candidate(2, result="pending"))]), 0, {"decision": "wait", "reason": "candidate-pending", "item_id": 2, "head_oid": item_head(2), "tree_oid": None}),
        ("pending-dependent-waits-despite-blocked-dependency", make_payload([make_item(1, state="blocked"), make_item(2, depends_on=[1], candidate=make_candidate(2, result="pending"))]), 0, {"decision": "wait", "reason": "candidate-pending", "item_id": 2, "head_oid": item_head(2), "tree_oid": None}),
        ("queued-not-skipped-by-pending-elsewhere", make_payload([make_item(1), make_item(2, state="queued"), make_item(3, candidate=make_candidate(3, result="pending"))]), 0, {"decision": "wait", "reason": "already-queued", "item_id": 2, "head_oid": item_head(2), "tree_oid": None}),
        ("transitive-blocked-ancestor-held", make_payload([make_item(1, state="blocked"), make_item(2, state="merged", depends_on=[1]), make_item(3, depends_on=[2])], mode="native", native="enabled"), 0, {"mode": "native", "decision": "blocked", "reason": "item-blocked", "item_id": 1, "head_oid": item_head(1), "tree_oid": None}),
        ("unicode-nbsp-branch-valid", make_payload([make_item(1)], provider="gitlab", target="gitlab.example.com:8443/group/project:release" + chr(160) + "hotfix"), 0, {"decision": "prepare", "reason": "candidate-absent", "item_id": 1, "provider": "gitlab", "target": "gitlab.example.com:8443/group/project:release" + chr(160) + "hotfix"}),
        ("synthetic-stale-c-pending-ignored", make_payload([make_item(1), make_item(2, candidate=make_candidate(2, result="pending", cand_base="c" * 40))]), 0, {"decision": "prepare", "reason": "candidate-absent", "item_id": 1}),
    ]
    failures = []
    for name, source, expected_exit, expected in cases:
        text = source if isinstance(source, str) else json.dumps(source)
        out = io.StringIO()
        err = io.StringIO()
        code = execute([], io.StringIO(text), out, err)
        problems = []
        if code != expected_exit:
            problems.append("exit " + str(code) + " != " + str(expected_exit))
        if expected_exit == 2:
            if out.getvalue():
                problems.append("stdout not empty on malformed input")
            try:
                err_obj = json.loads(err.getvalue())
            except ValueError:
                problems.append("stderr is not one JSON object")
            else:
                if err_obj.get("error") != "malformed-input":
                    problems.append("stderr error is not malformed-input")
        else:
            if err.getvalue():
                problems.append("stderr not empty on a decision")
            if out.getvalue().count("\n") != 1:
                problems.append("stdout is not exactly one line")
            try:
                obj = json.loads(out.getvalue())
            except ValueError:
                problems.append("stdout is not one JSON object")
            else:
                if expected is None:
                    problems.append("success case missing expected values")
                else:
                    for key, value in expected.items():
                        if obj.get(key) != value:
                            problems.append(key + " " + repr(obj.get(key)) + " != " + repr(value))
        if problems:
            failures.append({"case": name, "problems": problems})
    if failures:
        stderr.write(json.dumps({"self_check": "fail", "cases": len(cases), "failures": failures}, separators=(",", ":")) + "\n")
        return 1
    stdout.write(json.dumps({"self_check": "pass", "cases": len(cases)}, separators=(",", ":")) + "\n")
    return 0


def execute(argv, stdin, stdout, stderr):
    if argv == ["--self-check"]:
        return run_self_check(stdout, stderr)
    if argv == ["--help"] or argv == ["-h"]:
        stdout.write(USAGE)
        return 0
    if argv:
        stderr.write(json.dumps({"error": "invalid-arguments", "detail": USAGE.strip()}, separators=(",", ":")) + "\n")
        return 2
    try:
        try:
            text = stdin.read()
            if not text.strip():
                fail("stdin is empty; expected one JSON object")
            payload = json.loads(text, object_pairs_hook=object_without_duplicates)
        except MalformedInput:
            raise
        except RecursionError:
            stderr.write(json.dumps({"error": "malformed-input", "detail": "invalid JSON: nesting too deep"}, separators=(",", ":")) + "\n")
            return 2
        except json.JSONDecodeError as exc:
            detail = "invalid JSON: " + exc.msg + " at line " + str(exc.lineno) + " column " + str(exc.colno)
            stderr.write(json.dumps({"error": "malformed-input", "detail": detail}, separators=(",", ":")) + "\n")
            return 2
        except ValueError as exc:
            stderr.write(json.dumps({"error": "malformed-input", "detail": "invalid JSON: " + str(exc)}, separators=(",", ":")) + "\n")
            return 2
        validate(payload)
        output = decide(payload)
    except MalformedInput as exc:
        stderr.write(json.dumps({"error": "malformed-input", "detail": str(exc)}, separators=(",", ":")) + "\n")
        return 2
    stdout.write(json.dumps(output, separators=(",", ":")) + "\n")
    return 0


def main(argv=None):
    return execute(sys.argv[1:] if argv is None else argv, sys.stdin, sys.stdout, sys.stderr)


if __name__ == "__main__":
    raise SystemExit(main())
