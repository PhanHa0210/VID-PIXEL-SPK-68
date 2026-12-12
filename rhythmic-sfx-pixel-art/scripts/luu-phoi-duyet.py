
"""Record an explicitly approved mix and its reusable settings."""
import argparse
from datetime import datetime, timezone
import hashlib
import tempfile
from pathlib import Path

from audio_io import load_json, write_json


def _accept_locked(manifest_file, candidate_id, ledger_path, feedback):
    manifest=load_json(manifest_file)
    candidates=[v for v in manifest["candidates"] if v["id"]==candidate_id]
    if len(candidates)!=1:
        raise ValueError(f"Unknown candidate: {candidate_id}")
    selected=candidates[0]
    audio=manifest_file.parent/selected["file"]
    if hashlib.sha256(audio.read_bytes()).hexdigest()!=selected["sha256"]:
        raise ValueError("The candidate WAV differs from the manifest")
    performance=load_json(audio.parent/"performance.json")
    ledger=load_json(ledger_path) if ledger_path.exists() else {"version":1,"approvals":[]}
    match=[item for item in ledger["approvals"] if item["project"]==manifest["project"]]
    if match and match[-1]["sha256"]==selected["sha256"] and match[-1]["feedback"]==feedback:
        return match[-1]
    approved={"id":f"{manifest['project']}/{candidate_id}/{selected['sha256'][:10]}",
              "project":manifest["project"],"candidate":candidate_id,"sha256":selected["sha256"],
              "approved_on":datetime.now(timezone.utc).isoformat(timespec="seconds"),
              "feedback":feedback,"bpm":manifest["bpm"],"key":manifest["key"],
              "seed":manifest["seed"],"settings":selected["settings"],"quality":selected["quality"],
              "score_sha256":manifest["score_sha256"],
              "patterns":sorted({event["pattern"] for event in performance["events"]}),
              "sample_choices":{f"{p['event']}@{p['offset_beats']}":p["variant"] for p in performance["events"]}}
    ledger["approvals"].append(approved)
    with tempfile.NamedTemporaryFile(dir=ledger_path.parent,suffix=".json",delete=False) as handle:
        temp=Path(handle.name)
    try:
        write_json(temp,ledger)
        temp.replace(ledger_path)
    finally:
        temp.unlink(missing_ok=True)
    return approved


def accept(manifest_file,candidate_id,ledger_path,feedback):
    ledger_path.parent.mkdir(parents=True,exist_ok=True)
    lock=ledger_path.with_suffix(ledger_path.suffix+".lock")
    try:
        with lock.open("x",encoding="utf-8") as handle:
            handle.write("approval update\n")
    except FileExistsError as error:
        raise ValueError(f"Approval ledger already in use: {ledger_path}") from error
    try:
        return _accept_locked(manifest_file,candidate_id,ledger_path,feedback)
    finally:
        lock.unlink(missing_ok=True)


def main():
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument("manifest",type=Path)
    args.add_argument("candidate")
    args.add_argument("ledger",type=Path)
    args.add_argument("--feedback",required=True,help="Record the user's explicit choice and reason")
    a=args.parse_args()
    if not a.feedback.strip():
        args.error("--feedback cannot be empty")
    print(accept(a.manifest,a.candidate,a.ledger,a.feedback.strip())["id"])


if __name__=="__main__":
    main()
