"""Checks every manifest and skill against the rules the directories publish.

    python scripts/validate.py

Standard library only. It checks what can be checked offline: that the files
parse, agree with each other, and stay inside each directory's limits. It does
not replace a directory's own validator (`claude plugin validate .`, the
ChatGPT portal's upload check, `mcp-publisher`).
"""

from __future__ import annotations

import json
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+$")
RESERVED = {"claude", "anthropic", "official", "plugin", "mcp", "test"}
OPENAI_CATEGORIES = {
    "Productivity", "Creativity", "Developer Tools", "Business & Operations", "Data & Analytics",
    "Communication", "Education & Research", "Security", "Finance", "Healthcare", "Travel",
    "Entertainment", "Other",
}  # fmt: skip
JUNK = {".DS_Store", "Thumbs.db", "desktop.ini", "__MACOSX"}
IMAGE_OR_FONT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".woff", ".woff2", ".ttf", ".otf"}
TEXT = {".md", ".json", ".py", ".yml", ".yaml", ".txt", ".svg", ""}
SKILL_KEYS = {"name", "description"}
SECRET_RE = re.compile(r"(?i)(client_secret|api[_-]?key|authorization\s*:|bearer\s+[a-z0-9._-]{16,}|-----BEGIN)")

problems: list[str] = []


def bad(message: str) -> None:
    problems.append(message)


def load(path: str) -> dict:
    try:
        data = json.loads((ROOT / path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        bad(f"{path}: missing")
        return {}
    except json.JSONDecodeError as exc:
        bad(f"{path}: not valid JSON ({exc})")
        return {}
    if not isinstance(data, dict):
        bad(f"{path}: must be an object")
        return {}
    return data


def https(path: str, field: str, value: object, limit: int = 2048) -> None:
    if not isinstance(value, str) or not value.startswith("https://") or len(value) > limit:
        bad(f"{path}: {field} must be an https address of at most {limit} characters")


def text(path: str, field: str, value: object, limit: int, one_line: bool = False) -> None:
    if not isinstance(value, str) or not value.strip():
        bad(f"{path}: {field} is missing")
    elif len(value) > limit:
        bad(f"{path}: {field} is {len(value)} characters, the limit is {limit}")
    elif one_line and "\n" in value:
        bad(f"{path}: {field} must be one line")


def png_size(path: Path) -> tuple[int, int] | None:
    head = path.read_bytes()[:24]
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", head[16:24])


def asset(path: str, field: str, value: object) -> None:
    if not isinstance(value, str):
        bad(f"{path}: {field} is missing")
        return
    target = ROOT / value
    if ".." in Path(value).parts or not target.is_file():
        bad(f"{path}: {field} points at {value}, which is not a file in this repository")
        return
    if target.suffix == ".png":
        size = png_size(target)
        if not size or size[0] != size[1] or not 48 <= size[0] <= 4096:
            bad(f"{path}: {field} ({value}) must be a square PNG between 48 and 4096 pixels")


# --- the manifests ---------------------------------------------------------

claude = load("claude/.claude-plugin/plugin.json")
market = load(".claude-plugin/marketplace.json")
claude_mcp = load("claude/.mcp.json")
plugin = load("plugin.json")
mcp = load("mcp.json")
review_file = load("openai/review.json")
listing = load("openai/listing.json")
cursor = load(".cursor-plugin/plugin.json")
gemini = load("gemini-extension.json")
registry = load("server.json")

name = claude.get("name")
version = claude.get("version")
description = claude.get("description")

if not isinstance(name, str) or not NAME_RE.match(name) or len(name) > 64 or name in RESERVED:
    bad("claude/.claude-plugin/plugin.json: name must be lowercase letters, digits and single hyphens, and not a reserved word")
if not isinstance(version, str) or not SEMVER_RE.match(version):
    bad("claude/.claude-plugin/plugin.json: version must be MAJOR.MINOR.PATCH")
text("claude/.claude-plugin/plugin.json", "description", description, 1024)

for path, data in (("plugin.json", plugin), (".cursor-plugin/plugin.json", cursor), ("gemini-extension.json", gemini)):
    for field, expected in (("name", name), ("version", version), ("description", description)):
        if data.get(field) != expected:
            bad(f"{path}: {field} differs from claude/.claude-plugin/plugin.json")
if registry.get("version") != version:
    bad("server.json: version differs from claude/.claude-plugin/plugin.json")

# ChatGPT's ZIP carries its own top-level description (openai/listing.json):
# Claude's, with the plan names left out of its last sentence, and nothing else.
PLAN_TAIL, CHATGPT_TAIL = " Needs an Ulsa account (Free or Pro).", " Needs an Ulsa account."
if set(listing) - {"_comment", "description"}:
    bad("openai/listing.json: takes only description (and _comment)")
if isinstance(description, str) and description.endswith(PLAN_TAIL):
    if listing.get("description") != description[: -len(PLAN_TAIL)] + CHATGPT_TAIL:
        bad(f"openai/listing.json: description must be Claude's, ending with {CHATGPT_TAIL.strip()!r} instead of {PLAN_TAIL.strip()!r}")
elif listing.get("description") != description:
    bad("openai/listing.json: description must equal claude/.claude-plugin/plugin.json's")
if re.search(r"(?i)\b(pro|free|plans?|upgrade|pricing)\b", listing.get("description") or ""):
    bad("openai/listing.json: no plan names in ChatGPT's description")

# Claude
if not isinstance(claude.get("author"), dict) or not claude["author"].get("name"):
    bad("claude/.claude-plugin/plugin.json: author.name is missing")
for field in ("documentationUrl", "supportUrl", "privacyPolicyUrl", "termsOfServiceUrl"):
    https("claude/.claude-plugin/plugin.json", field, claude.get(field))
asset("claude/.claude-plugin/plugin.json", "icon", "claude/.claude-plugin/icon.png")
if not claude.get("license") and not (ROOT / "LICENSE").is_file():
    bad("no LICENSE file and no license field")

entries = market.get("plugins") or []
if not market.get("name") or not (market.get("owner") or {}).get("name"):
    bad(".claude-plugin/marketplace.json: name and owner.name are required")
if len(entries) != 1 or entries[0].get("name") != name or entries[0].get("source") != "./claude":
    bad(".claude-plugin/marketplace.json: expected one plugin entry with this plugin's name and source ./claude")
elif "version" in entries[0]:
    bad(".claude-plugin/marketplace.json: leave version out of the entry (plugin.json sets it)")

# The server's address, the same everywhere
urls = {}
server = (claude_mcp.get("mcpServers") or {}).get(name) or {}
if server.get("type") != "http":
    bad('claude/.mcp.json: the server needs "type": "http"')
urls["claude/.mcp.json"] = server.get("url")
server = (mcp.get("mcpServers") or {}).get(name) or {}
if server.get("type") != "streamable-http":
    bad('mcp.json: the server needs "type": "streamable-http"')
urls["mcp.json"] = server.get("url")
urls[".cursor-plugin/plugin.json"] = ((cursor.get("mcpServers") or {}).get(name) or {}).get("url")
urls["gemini-extension.json"] = ((gemini.get("mcpServers") or {}).get(name) or {}).get("httpUrl")
remotes = registry.get("remotes") or [{}]
urls["server.json"] = remotes[0].get("url")
if remotes[0].get("type") != "streamable-http":
    bad('server.json: the remote needs "type": "streamable-http"')
address = urls["claude/.mcp.json"]
https("claude/.mcp.json", "url", address)
for path, url in urls.items():
    if url != address:
        bad(f"{path}: the server address differs from claude/.mcp.json ({url!r})")

# Agent Plugins and OpenAI
if plugin.get("$schema") != "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json":
    bad("plugin.json: $schema must be the Agent Plugins 1.0.0 plugin schema")
if mcp.get("$schema") != "https://agent-plugins.org/schemas/1.0.0/mcp.schema.json":
    bad("mcp.json: $schema must be the Agent Plugins 1.0.0 mcp schema")
allowed_top = {"$schema", "name", "version", "description", "author", "homepage", "repository", "license", "keywords", "extensions"}
for key in set(plugin) - allowed_top:
    bad(f"plugin.json: {key} is not a field of the Agent Plugins format")
if len(plugin.get("keywords") or []) > 25:
    bad("plugin.json: at most 25 keywords")

openai = (plugin.get("extensions") or {}).get("com.openai") or {}
face = openai.get("interface") or {}
text("plugin.json", "interface.displayName", face.get("displayName"), 30, one_line=True)
text("plugin.json", "interface.shortDescription", face.get("shortDescription"), 30, one_line=True)
text("plugin.json", "interface.longDescription", face.get("longDescription"), 4000)
text("plugin.json", "interface.developerName", face.get("developerName"), 80, one_line=True)
if face.get("category") not in OPENAI_CATEGORIES:
    bad("plugin.json: interface.category is not one of OpenAI's categories")
capabilities = face.get("capabilities") or []
if len(capabilities) > 20 or any(not isinstance(c, str) or len(c) > 120 for c in capabilities):
    bad("plugin.json: interface.capabilities takes at most 20 entries of at most 120 characters")
for field in ("websiteURL", "supportURL", "privacyPolicyURL", "termsOfServiceURL"):
    https("plugin.json", f"interface.{field}", face.get(field), 1024)
prompts = face.get("defaultPrompt") or []
if not 1 <= len(prompts) <= 3 or len(set(prompts)) != len(prompts) or any(len(p) > 128 or "@" in p for p in prompts):
    bad("plugin.json: interface.defaultPrompt takes 1 to 3 different prompts of at most 128 characters, without @")
if not re.match(r"^#[0-9A-Fa-f]{6}$", face.get("brandColor") or ""):
    bad("plugin.json: interface.brandColor must be #RRGGBB")
for field in ("logo", "composerIcon"):
    value = face.get(field)
    if not isinstance(value, str) or not value.startswith("./"):
        bad(f"plugin.json: interface.{field} must be a ./ path")
    else:
        asset("plugin.json", f"interface.{field}", value)
if "review" in openai or "publication" in openai:
    bad("plugin.json: keep review and publication in openai/review.json (the ZIP build merges them)")

auth = (((server.get("extensions") or {}).get("com.openai") or {}).get("auth")) or {}
if auth.get("type") != "oauth" or (auth.get("client") or {}) != {"mode": "dcr"}:
    bad("mcp.json: the OpenAI auth block must be oauth with client.mode dcr")
origin = (address or "").rsplit("/", 1)[0]
for field in ("authorizationUrl", "tokenUrl", "registrationUrl"):
    https("mcp.json", f"auth.{field}", auth.get(field))
    if isinstance(auth.get(field), str) and not auth[field].startswith(origin + "/"):
        bad(f"mcp.json: auth.{field} is not on the server's own host")

review = review_file.get("review") or {}
cases = review.get("test_cases") or {}
positive, negative = cases.get("positive") or [], cases.get("negative") or []
if len(positive) != 5 or len(negative) != 3:
    bad("openai/review.json: the review takes exactly 5 positive and 3 negative test cases")
for case in positive:
    if not all(isinstance(case.get(k), str) and case[k] for k in ("description", "prompt", "tools_triggered", "expected_behavior")):
        bad("openai/review.json: a positive case needs description, prompt, tools_triggered and expected_behavior")
for case in negative:
    if not all(isinstance(case.get(k), str) and case[k] for k in ("description", "prompt", "expected_behavior")):
        bad("openai/review.json: a negative case needs description, prompt and expected_behavior")
if "test_credentials" in json.dumps(review_file) or "reviewer_instructions" in json.dumps(review_file):
    bad("openai/review.json: credentials and reviewer instructions go in the portal, never in a file")
if "demo_recording_url" in review:
    bad("openai/review.json: pass the demo recording with --demo-url when building the ZIP")
publication = review_file.get("publication") or {}
if not publication.get("release_notes"):
    bad("openai/review.json: publication.release_notes is missing")
if any(not re.match(r"^[A-Z]{2}$", str(c)) for c in publication.get("countries") or []):
    bad("openai/review.json: publication.countries takes two-letter country codes")

# The MCP Registry
if not re.match(r"^[a-zA-Z0-9.-]+/[a-zA-Z0-9._-]+$", registry.get("name") or ""):
    bad("server.json: name must look like ai.ulsa/ulsa")
text("server.json", "description", registry.get("description"), 100)
text("server.json", "title", registry.get("title"), 100)

# Gemini CLI
context = gemini.get("contextFileName")
if context and not (ROOT / context).is_file():
    bad(f"gemini-extension.json: contextFileName points at {context}, which is missing")

# --- the skills ------------------------------------------------------------

skills_dir = ROOT / "skills"
skill_dirs = sorted(p for p in skills_dir.iterdir() if p.is_dir()) if skills_dir.is_dir() else []
if not skill_dirs:
    bad("skills/: no skills")
for folder in skill_dirs:
    where = f"skills/{folder.name}/SKILL.md"
    file = folder / "SKILL.md"
    if not file.is_file():
        bad(f"{where}: missing")
        continue
    body = file.read_text(encoding="utf-8")
    match = re.match(r"^---\n(.*?)\n---\n(.*)$", body, re.S)
    if not match:
        bad(f"{where}: must start with front matter between --- lines")
        continue
    front = {}
    for line in match.group(1).splitlines():
        key, sep, value = line.partition(":")
        if not sep or not key.strip() or line[:1].isspace():
            bad(f"{where}: front matter must be plain `key: value` lines, one line each")
            continue
        front[key.strip()] = value.strip()
    if set(front) != SKILL_KEYS:
        bad(f"{where}: front matter must have exactly name and description")
    if front.get("name") != folder.name or not NAME_RE.match(folder.name) or len(folder.name) > 64:
        bad(f"{where}: name must equal the folder's name (lowercase letters, digits, single hyphens)")
    if isinstance(name, str) and len(f"{name}:{folder.name}") > 64:
        bad(f"{where}: plugin and skill name together exceed 64 characters")
    described = front.get("description", "")
    if not 1 <= len(described) <= 1024:
        bad(f"{where}: description must be 1 to 1024 characters")
    if described[:1] in "\"'[{>|&*!%@`" or ": " in described or " #" in described:
        bad(f"{where}: description would not read as a plain YAML string (quote marks, ': ' or ' #')")
    if re.search(r"<[a-zA-Z/]", described):
        bad(f"{where}: no tags in a description")
    if not match.group(2).strip():
        bad(f"{where}: the body is empty")

# --- the Claude folder -----------------------------------------------------

# Claude's directory takes only Markdown, JSON and pictures from a publisher that
# is not Verified, so claude/ holds the plugin alone and is the folder submitted.
CLAUDE_FILES = {".claude-plugin/plugin.json", ".claude-plugin/icon.png", ".mcp.json", "README.md", "LICENSE"}


def files_in(folder: Path) -> dict[str, bytes]:
    return {p.relative_to(folder).as_posix(): p.read_bytes() for p in folder.rglob("*") if p.is_file()}


inside = files_in(ROOT / "claude")
for extra in sorted(n for n in inside if n not in CLAUDE_FILES and not n.startswith("skills/")):
    bad(f"claude/{extra}: only the plugin's own files belong in claude/")
for missing in sorted(CLAUDE_FILES - set(inside)):
    bad(f"claude/{missing}: missing")
if files_in(ROOT / "claude" / "skills") != files_in(ROOT / "skills"):
    bad("claude/skills differs from skills/: copy skills/ over it")

# --- the repository --------------------------------------------------------

readme = ROOT / "README.md"
if not readme.is_file():
    bad("README.md: missing")
else:
    prose = re.sub(r"```.*?```", " ", readme.read_text(encoding="utf-8"), flags=re.S)
    if len(prose.split()) < 40:
        bad("README.md: needs at least 40 words outside code blocks")
for forbidden in ("CLAUDE.md", "bin", ".gitattributes", ".npmrc"):
    if (ROOT / forbidden).exists():
        bad(f"{forbidden}: must not be at the plugin's root")

count = 0
for path in ROOT.rglob("*"):
    parts = path.relative_to(ROOT).parts
    if parts[0] in (".git", "dist") or "__pycache__" in parts:
        continue
    where = "/".join(parts)
    if path.name in JUNK:
        bad(f"{where}: remove it")
    if path.is_symlink():
        bad(f"{where}: no symbolic links")
    if not path.is_file():
        continue
    count += 1
    size = path.stat().st_size
    suffix = path.suffix.lower()
    if size >= 5 * 1024 * 1024:
        bad(f"{where}: 5 MiB or more")
    if suffix not in IMAGE_OR_FONT and size > 256 * 1024:
        bad(f"{where}: a file over 256 KiB that is not a picture is held for review")
    if suffix not in IMAGE_OR_FONT and suffix not in TEXT:
        bad(f"{where}: a file type the directories hold for review")
    if suffix in TEXT and suffix != ".svg" and path.name != "validate.py":
        if SECRET_RE.search(path.read_text(encoding="utf-8", errors="replace")):
            bad(f"{where}: looks like it holds a credential")
if count > 512:
    bad(f"{count} files: more than 512 is held for review")

if problems:
    print(f"{len(problems)} problem(s):")
    for problem in problems:
        print("  - " + problem)
    sys.exit(1)
print(f"OK: {name} {version}, {len(skill_dirs)} skills, {count} files, server {address}")
