"""Run the four pinned Windows checkpoints sequentially through unsloth-run."""
import json
import subprocess
import sys

from .studio import DATA, HERE, SWITCHER, api, check_live, complete, experiment, CHECKPOINTS
from .studio_report import ARCHIVE, archive, filename, render, score, load, verify_prompts


def loaded():
    # Studio marks all equivalent Ollama tags loaded. Use the switcher's exact selection.
    return json.loads(subprocess.check_output([sys.executable, SWITCHER]))["loaded"]


def switch(model):
    subprocess.run([sys.executable, SWITCHER, model], check=True)
    if model not in [m["id"] for m in api("models")["data"] if m.get("loaded")]:
        raise RuntimeError(f"Studio did not confirm {model}")


def main():
    before = loaded()
    if len(before) > 1:
        raise SystemExit("Multiple models are already loaded")
    try:
        for name, row in CHECKPOINTS.items():
            path = ARCHIVE / filename(name)
            if path.exists():
                record = load(path)
                score(record, row["model"])
                verify_prompts(record)
                continue
            check_live(row)
            if row["model"] not in loaded():
                switch(row["model"])
            print("Running", name, flush=True)
            folder = DATA / "raw/studio" / name
            folder.mkdir(parents=True, exist_ok=True)
            experiment(row["model"], folder, complete)
            archive(name)
        report = render(verify=True, pinned=True)
        target = HERE / "checkpoints.md"
        if not target.exists():
            with target.open("x", encoding="utf-8") as file:
                file.write(report)
        elif target.read_text(encoding="utf-8") != report:
            raise ValueError("Check differences in the existing report")
        print(report)
    finally:
        if before and before[0] not in loaded():
            switch(before[0])


if __name__ == "__main__":
    main()
