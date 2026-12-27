"""Ask each local model the 50 questions through Ollama and save every reply with its timing.

  python run_models.py --model qwen2.5-coder:7b [--model ...] [--tries 3] [--only T01,S05]

Same settings for every model: temperature 0, seed = try number, context 8192 tokens, at most
8192 new tokens per answer (a reply that hits it counts as "loop"). Thinking models keep their
default thinking mode, and the thinking tokens count in the time and token figures.

Each reply is saved to results/raw/<model>/<question>_try<n>.json. A saved reply is not asked
again, so a stopped run picks up where it left off. The SQL is not run here; grade.py does that
afterwards, so the database never competes with the model for memory.

Memory: a background thread samples the resident memory of all Ollama processes every 0.5 s,
and /api/ps gives the size of the loaded model. Both peaks go into results/runs/<model>.json.
"""
import argparse
import json
import os
import platform
import subprocess
import threading
import time
from pathlib import Path

import psutil
import requests

from grade import safe_name
from prompts import build_messages
from questions import QUESTIONS

HERE = Path(__file__).parent
OLLAMA = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434")
NUM_CTX = 8192
NUM_PREDICT = 8192
CALL_TIMEOUT_S = 1800
QUIET_LOAD = 4.0          # wait for a 1-minute load under this before each model
QUIET_MIN_FREE = 0.30     # and at least this share of memory available
BUSY_NAMES = ("ffmpeg", "whisper", "HandBrake")


def busy_processes():
    """Heavy jobs that are running now. Jobs paused with SIGSTOP (state T, psutil 'stopped') do not count."""
    running, paused = [], []
    for p in psutil.process_iter(["name", "status"]):
        n = p.info["name"] or ""
        if any(b.lower() in n.lower() for b in BUSY_NAMES):
            (paused if p.info["status"] == psutil.STATUS_STOPPED else running).append(n)
    return running, paused


def machine_state():
    vm = psutil.virtual_memory()
    running, paused = busy_processes()
    return {"load1": round(psutil.getloadavg()[0], 2), "free_share": round(vm.available / vm.total, 3),
            "busy": running, "busy_running_count": len(running), "paused_count": len(paused)}


STOP_AT = None  # epoch seconds; set by --stop-at so a booked slot is never overrun


def past_stop():
    return STOP_AT is not None and time.time() >= STOP_AT


def wait_until_quiet(max_wait_s=6 * 3600):
    """Do not start a model while the Mac is busy with other heavy work (renders, transcribing)."""
    t0 = time.time()
    while True:
        st = machine_state()
        if st["load1"] < QUIET_LOAD and st["free_share"] >= QUIET_MIN_FREE and not st["busy"]:
            return st
        if past_stop():
            raise SystemExit(f"stop time reached while waiting for a quiet machine: {st}")
        if time.time() - t0 > max_wait_s:
            raise SystemExit(f"machine never got quiet: {st}")
        print(f"waiting for a quiet machine: {st}", flush=True)
        time.sleep(20)


class MemorySampler(threading.Thread):
    def __init__(self):
        super().__init__(daemon=True)
        self.peak_ollama_rss = 0
        self.peak_used = 0
        self.min_available = None
        self._halt = threading.Event()

    def run(self):
        while not self._halt.is_set():
            rss = 0
            for p in psutil.process_iter(["name"]):
                try:
                    if "ollama" in (p.info["name"] or "").lower():
                        rss += p.memory_info().rss
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
            vm = psutil.virtual_memory()
            self.peak_ollama_rss = max(self.peak_ollama_rss, rss)
            self.peak_used = max(self.peak_used, vm.total - vm.available)
            self.min_available = vm.available if self.min_available is None else min(self.min_available, vm.available)
            self._halt.wait(0.5)

    def stop(self):
        self._halt.set()


def machine_info():
    info = {"platform": platform.platform(), "python": platform.python_version(),
            "ram_gb": round(psutil.virtual_memory().total / 2**30, 1), "cpu_count": psutil.cpu_count()}
    try:
        info["chip"] = subprocess.run(["sysctl", "-n", "machdep.cpu.brand_string"], capture_output=True, text=True).stdout.strip()
        info["model"] = subprocess.run(["sysctl", "-n", "hw.model"], capture_output=True, text=True).stdout.strip()
    except OSError:
        pass
    try:
        info["ollama"] = requests.get(f"{OLLAMA}/api/version", timeout=5).json().get("version")
    except requests.RequestException:
        pass
    return info


def model_details(model):
    r = requests.post(f"{OLLAMA}/api/show", json={"model": model}, timeout=30)
    r.raise_for_status()
    d = r.json()
    det = d.get("details", {})
    return {"family": det.get("family"), "parameter_size": det.get("parameter_size"),
            "quantization": det.get("quantization_level"), "format": det.get("format"),
            "digest": next((m.get("digest") for m in requests.get(f"{OLLAMA}/api/tags", timeout=10).json().get("models", [])
                            if m.get("name") == model or m.get("model") == model), None),
            "capabilities": d.get("capabilities")}


def loaded_size(model):
    try:
        for m in requests.get(f"{OLLAMA}/api/ps", timeout=5).json().get("models", []):
            if m.get("name") == model or m.get("model") == model:
                return m.get("size"), m.get("size_vram")
    except requests.RequestException:
        pass
    return None, None


def ask(model, q, try_no):
    body = {"model": model, "messages": build_messages(q), "stream": False, "keep_alive": "30m",
            "options": {"temperature": 0, "seed": try_no, "num_ctx": NUM_CTX, "num_predict": NUM_PREDICT}}
    t0 = time.perf_counter()
    try:
        r = requests.post(f"{OLLAMA}/api/chat", json=body, timeout=CALL_TIMEOUT_S)
        r.raise_for_status()
        d = r.json()
    except requests.RequestException as e:
        return {"id": q["id"], "try": try_no, "model": model, "error": str(e)[:500],
                "seconds": round(time.perf_counter() - t0, 3)}
    secs = time.perf_counter() - t0
    msg = d.get("message", {})
    ev, evd = d.get("eval_count") or 0, d.get("eval_duration") or 0
    return {"id": q["id"], "try": try_no, "model": model,
            "content": msg.get("content", ""), "thinking": msg.get("thinking"),
            "done_reason": d.get("done_reason"), "seconds": round(secs, 3),
            "eval_count": ev, "eval_tok_s": round(ev / (evd / 1e9), 2) if evd else None,
            "prompt_eval_count": d.get("prompt_eval_count"),
            "load_s": round((d.get("load_duration") or 0) / 1e9, 3),
            "total_s": round((d.get("total_duration") or 0) / 1e9, 3)}


def run_model(model, try_list, only):
    out_dir = HERE / "results" / "raw" / safe_name(model)
    out_dir.mkdir(parents=True, exist_ok=True)
    qs = [q for q in QUESTIONS if not only or q["id"] in only]
    quiet = wait_until_quiet()
    sampler = MemorySampler()
    sampler.start()
    started = time.time()
    # warm up: load the model once so the first question does not pay the load time
    warm = requests.post(f"{OLLAMA}/api/generate", json={"model": model, "prompt": "", "keep_alive": "30m"}, timeout=CALL_TIMEOUT_S)
    warm.raise_for_status()
    load_s = round(time.time() - started, 2)
    size, size_vram = loaded_size(model)
    asked = 0
    for t in try_list:
        for q in qs:
            f = out_dir / f"{q['id']}_try{t}.json"
            if f.exists():
                continue
            if past_stop():
                print("stop time reached, ending cleanly", flush=True)
                break
            rep = ask(model, q, t)
            rep["machine_after"] = machine_state()  # replies taken on a busy machine are flagged, not hidden
            f.write_text(json.dumps(rep, indent=1))
            asked += 1
            status = rep.get("error") or rep.get("done_reason")
            print(f"{model} {q['id']} try {t}: {rep['seconds']:.1f} s, {rep.get('eval_count')} tokens, {status}", flush=True)
    sampler.stop()
    sampler.join()
    run = {"model": model, "details": model_details(model), "machine": machine_info(),
           "settings": {"temperature": 0, "seed": "try number", "num_ctx": NUM_CTX, "num_predict": NUM_PREDICT, "tries_this_part": list(try_list)},
           "machine_at_start": quiet, "load_s": load_s, "loaded_size_bytes": size, "loaded_size_vram_bytes": size_vram,
           "peak_ollama_rss_bytes": sampler.peak_ollama_rss, "peak_system_used_bytes": sampler.peak_used,
           "min_available_bytes": sampler.min_available, "replies_asked_this_run": asked,
           "wall_s": round(time.time() - started, 1), "finished": time.strftime("%Y-%m-%dT%H:%M:%S")}
    runs = HERE / "results" / "runs"
    runs.mkdir(parents=True, exist_ok=True)
    f = runs / f"{safe_name(model)}.json"
    if f.exists():  # a resumed run: keep the worst memory figures of all parts
        old = json.loads(f.read_text())
        run["parts"] = old.get("parts", 1) + 1
        for k in ("peak_ollama_rss_bytes", "peak_system_used_bytes"):
            run[k] = max(run[k] or 0, old.get(k) or 0)
        if old.get("min_available_bytes") is not None:
            run["min_available_bytes"] = min(run["min_available_bytes"], old["min_available_bytes"])
    f.write_text(json.dumps(run, indent=1))
    # unload, so the next model starts from the same empty state
    requests.post(f"{OLLAMA}/api/generate", json={"model": model, "keep_alive": 0}, timeout=120)


def main():
    global STOP_AT, QUIET_LOAD, wait_until_quiet
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", action="append", required=True)
    ap.add_argument("--tries", type=int, default=3)
    ap.add_argument("--only", help="comma separated question ids, for a quick check")
    ap.add_argument("--quiet-load", type=float, default=QUIET_LOAD, help="1-minute load a model may start under")
    ap.add_argument("--stop-at", help="local time YYYY-MM-DDTHH:MM; no new question starts after it")
    ap.add_argument("--no-wait", action="store_true", help="skip the quiet-machine wait (quick checks only)")
    a = ap.parse_args()
    only = set(a.only.split(",")) if a.only else None
    if a.no_wait:
        wait_until_quiet = machine_state  # noqa: F811 - quick checks only, never for published runs
    QUIET_LOAD = a.quiet_load
    if a.stop_at:
        STOP_AT = time.mktime(time.strptime(a.stop_at, "%Y-%m-%dT%H:%M"))
    # try 1 for every model first, then try 2, then try 3: if the slot ends early,
    # every model still has complete tries instead of some models having none
    for t in range(1, a.tries + 1):
        for m in a.model:
            if past_stop():
                print("stop time reached, not starting", m, "try", t, flush=True)
                return
            run_model(m, [t], only)


if __name__ == "__main__":
    main()
