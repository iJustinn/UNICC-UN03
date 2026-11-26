"""Load a run-config folder (see reference/config-guide.md).

Every *.md file in the folder may contain fenced ```json blocks. Each block is a JSON object; their top-level keys
are merged (scope, tools, branches, verification, blinding, people, validation, ...). Prose outside the blocks is
for the agent and humans; scripts read only the JSON. Standard library only.

Paths in "scope" are relative to scope.project_root, which itself is relative to the config folder.
"""
import glob, json, os, re

_BLOCK = re.compile(r"```json[ \t]*\n(.*?)\n```", re.S)


def load(cfg_dir):
    cfg = {}
    files = sorted(glob.glob(os.path.join(cfg_dir, "*.md")))
    if not files:
        raise SystemExit(f"no .md config files in {cfg_dir}")
    for f in files:
        for i, block in enumerate(_BLOCK.findall(open(f, encoding="utf-8").read()), 1):
            try:
                d = json.loads(block)
            except json.JSONDecodeError as e:
                raise SystemExit(f"{os.path.basename(f)}: JSON block {i} is invalid: {e}")
            for k, v in d.items():
                if k in cfg:
                    raise SystemExit(f"{os.path.basename(f)}: key '{k}' is defined in more than one config file")
                cfg[k] = v
    for need in ("scope", "tools"):
        if need not in cfg:
            raise SystemExit(f"config is missing the '{need}' block (scope.md / tools.md)")
    cfg["_dir"] = os.path.abspath(cfg_dir)
    cfg["_root"] = os.path.abspath(os.path.join(cfg_dir, cfg["scope"].get("project_root", ".")))
    return cfg


def path(cfg, rel):
    """Resolve a scope path (relative to project_root) to an absolute path."""
    return rel if os.path.isabs(rel) else os.path.join(cfg["_root"], rel)


def out(cfg, *parts):
    return os.path.join(path(cfg, cfg["scope"]["output_dir"]), *parts)


def work(cfg, *parts):
    return os.path.join(path(cfg, cfg["scope"]["work_dir"]), *parts)


def tool_map(cfg):
    """{'T1': {'code':'T1','name':'ChatGPT','tool_name':'chatgpt',...}, ...} in config order."""
    return {t["code"]: t for t in cfg["tools"]}


def runs_log(cfg):
    return out(cfg, cfg["scope"]["runs_log_name"])


def prompts_path(cfg):
    return work(cfg, "prompts.json")


def run_id_regex(cfg):
    """Regex matching run_ids built by make_runs.py: groups = base, tool code, run number, suffix."""
    s = cfg["scope"]
    sufs = [x for x in (s.get("native_suffix"), (s.get("language_twins") or {}).get("suffix")) if x]
    alt = "|".join(re.escape(x.lstrip("-")) for x in sufs)
    return re.compile(r"([A-Z]{2}\d\d)-(T\d+)-R(\d+)" + (rf"(?:-({alt}))?$" if alt else "$"))
