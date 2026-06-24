"""Offline test harness (syntax + non-PIL logic) — runs without a Python venv."""
import ast
import os
import sys

REPO = os.path.dirname(os.path.abspath(__file__))
TARGETS = [
    "main.py",
    "utils/text_handler.py",
    "utils/member_card_factory.py",
    "utils/get_reddit_post_handler.py",
    "utils/card_theme_handler.py",
    "utils/get_banner_handler.py",
    "cogs/status_and_activities.py",
]

print("=== Test 1: AST parse all target files ===")
for rel in TARGETS:
    path = os.path.join(REPO, rel)
    if not os.path.exists(path):
        print(f"  FAIL: {rel} missing")
        sys.exit(1)
    with open(path, "r", encoding="utf-8") as f:
        src = f.read()
    try:
        tree = ast.parse(src, filename=path)
    except SyntaxError as e:
        print(f"  FAIL: {rel} -- {e}")
        sys.exit(1)
    # Count functions/classes for a quick smoke check
    n_funcs = sum(1 for n in ast.walk(tree) if isinstance(n, ast.FunctionDef))
    n_classes = sum(1 for n in ast.walk(tree) if isinstance(n, ast.ClassDef))
    print(f"  OK: {rel:50s} ({n_classes} classes, {n_funcs} funcs)")

print()
print("=== Test 2: Verify optimized structure is present ===")

# 1. TextHandler has font cache
with open(os.path.join(REPO, "utils/text_handler.py")) as f:
    src = f.read()
assert "_font_cache" in src, "TextHandler._font_cache missing"
assert "_font_cache[" in src, "TextHandler cache not actually used"
print("  OK: TextHandler uses _font_cache")

# 2. MemberCardFactory has class-level caches
with open(os.path.join(REPO, "utils/member_card_factory.py")) as f:
    src = f.read()
assert "_font_cache" in src, "MemberCardFactory._font_cache missing"
assert "_themes_cache" in src, "MemberCardFactory._themes_cache missing"
assert "get_font" in src, "MemberCardFactory.get_font missing"
assert "os.path.join" in src, "MemberCardFactory should use os.path.join"
assert "f\"{self.image_path}/{randomized_image}\"" not in src, "Old f-string path concat found"
print("  OK: MemberCardFactory has caches + os.path.join")

# 3. card_theme_handler delegates to MemberCardFactory
with open(os.path.join(REPO, "utils/card_theme_handler.py")) as f:
    src = f.read()
assert "MemberCardFactory._load_themes_cached" in src, "Should delegate to MemberCardFactory cache"
print("  OK: card_theme_handler delegates to MemberCardFactory")

# 4. status_and_activities has module-level cache
with open(os.path.join(REPO, "cogs/status_and_activities.py")) as f:
    src = f.read()
assert "_activities_cache" in src, "Module-level _activities_cache missing"
assert "_load_activities_cached" in src, "_load_activities_cached missing"
print("  OK: status_and_activities caches activities")

# 5. main.py has reduced intents
with open(os.path.join(REPO, "main.py")) as f:
    src = f.read()
assert "Intents.default()" in src, "Should use Intents.default()"
assert "Intents.all()" not in src, "Should NOT use Intents.all()"
assert "intents.members = True" in src, "Should enable members intent"
print("  OK: main.py uses reduced intents")

# 6. Dockerfile
with open(os.path.join(REPO, "Dockerfile")) as f:
    dockerfile = f.read()
assert "python:3.11-slim" in dockerfile
assert "USER sphinx" in dockerfile, "Dockerfile should drop to non-root"
assert "WORKDIR /projects/Sphinx" in dockerfile
print("  OK: Dockerfile has expected content")

# 7. Scripts exist
for script in ["start.sh", "update.sh", "deploy.sh"]:
    path = os.path.join(REPO, script)
    assert os.path.exists(path), f"{script} missing"
    with open(path) as f:
        src = f.read()
    # Basic bash sanity checks
    assert src.startswith("#!/bin/bash"), f"{script} missing shebang"
    assert "set -e" in src, f"{script} missing 'set -e'"
    assert "docker" in src, f"{script} should reference docker"
    print(f"  OK: {script} exists and has basic bash structure")

# 8. docker-compose.yml exists at parent
compose = os.path.join(os.path.dirname(REPO), "docker-compose.yml")
assert os.path.exists(compose), "docker-compose.yml missing at parent"
with open(compose) as f:
    text = f.read()
assert "sphinx" in text and "build" in text and "env_file" in text
print(f"  OK: docker-compose.yml at {compose}")

print()
print("=== All offline tests passed ===")
