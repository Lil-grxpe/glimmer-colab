# À exécuter sur la VM Colab (session "glimmer") :
#   PYTHON_KEYRING_BACKEND=keyring.backends.fail.Keyring \
#     colab exec -s glimmer --timeout 900 -f bootstrap_remote.py
# Idempotent : télécharge ce qui manque, (re)démarre llama-server sur le T4 en CUDA.
# Modèle : Gemma 4 26B-A4B-it ultra-uncensored-heretic (MoE 4B actifs, GGUF i1-IQ3_S) — T4 15 Go.
import glob
import os
import pathlib
import shutil
import signal
import subprocess
import sys
import time
import urllib.request

MODEL = "/content/gemma-heretic/gemma-4-26B-A4B-it-ultra-uncensored-heretic.i1-IQ3_S.gguf"
HF_REPO = "mradermacher/gemma-4-26B-A4B-it-ultra-uncensored-heretic-i1-GGUF"
HF_FILE = "gemma-4-26B-A4B-it-ultra-uncensored-heretic.i1-IQ3_S.gguf"
MODEL_MIN_BYTES = 12_000_000_000
LLAMA_DIR = "/content/prebuilt/llama-b13774"
CUDART_DIR = "/content/prebuilt/cudart-llama-b13774-bin-ubuntu-cuda-12.8-x64"
RELEASE = "https://github.com/ggml-org/llama.cpp/releases/download/b13774"
PORT = 9931
API_KEY = "colab-gemma"
ALIAS = "gemma-4-26b"
CTX = 65536


def run(cmd, **kw):
    print("$", " ".join(cmd) if isinstance(cmd, list) else cmd, flush=True)
    subprocess.run(cmd, check=True, **kw)


def ensure_model():
    if os.path.exists(MODEL) and os.path.getsize(MODEL) >= MODEL_MIN_BYTES:
        print("modèle déjà présent")
        return
    run(["pip", "install", "-q", "-U", "huggingface_hub"])
    os.makedirs("/content/gemma-heretic", exist_ok=True)
    run(["hf", "download", HF_REPO, HF_FILE, "--local-dir", "/content/gemma-heretic"])


def ensure_llama():
    binary = os.path.join(LLAMA_DIR, "llama-server")
    if not os.path.exists(binary):
        os.makedirs("/content/prebuilt", exist_ok=True)
        tarballs = [
            "llama-b13774-bin-ubuntu-cuda-12.8-x64.tar.gz",
            "cudart-llama-b13774-bin-ubuntu-cuda-12.8-x64.tar.gz",
        ]
        for name in tarballs:
            run(["curl", "-fL", "--retry", "3", "-o", f"/content/prebuilt/{name}", f"{RELEASE}/{name}"])
        for name in tarballs:
            run(["tar", "-xzf", f"/content/prebuilt/{name}", "-C", "/content/prebuilt"])
    # les libs CUDA runtime doivent être trouvables par le backend ggml-cuda
    for f in glob.glob(CUDART_DIR + "/*.so*"):
        dst = os.path.join(LLAMA_DIR, os.path.basename(f))
        if not os.path.exists(dst):
            shutil.copy2(f, dst)
    return binary


def stop_old():
    try:
        pid = int(pathlib.Path("/content/server.pid").read_text())
        os.killpg(os.getpgid(pid), signal.SIGTERM)
        time.sleep(2)
        print("ancien serveur arrêté")
    except Exception:
        pass


def start_server(binary):
    env = dict(os.environ, LD_LIBRARY_PATH=f"{LLAMA_DIR}:{CUDART_DIR}:/usr/lib64-nvidia")
    log = open("/content/server.log", "w")
    p = subprocess.Popen([
        binary,
        "-m", MODEL,
        "--alias", ALIAS,
        "--jinja", "-ngl", "99", "-fa", "on", "-np", "1",
        "-c", str(CTX),
        "-ctk", "q8_0", "-ctv", "q8_0",
        "--temp", "1.0", "--top-p", "0.95", "--top-k", "64",
        "--host", "127.0.0.1", "--port", str(PORT),
        "--api-key", API_KEY,
    ], env=env, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
    pathlib.Path("/content/server.pid").write_text(str(p.pid))
    print("llama-server pid", p.pid, flush=True)

    for i in range(60):
        time.sleep(5)
        if p.poll() is not None:
            print("le serveur s'est arrêté :")
            print(pathlib.Path("/content/server.log").read_text(errors="replace")[-3000:])
            sys.exit(1)
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health", timeout=3) as r:
                if r.status == 200:
                    print(f"prêt après {i * 5}s (ctx={CTX}, alias={ALIAS})")
                    return
        except Exception:
            pass
        if i % 3 == 0:
            print(f"... chargement {i * 5}s", flush=True)
    print("timeout au chargement :")
    print(pathlib.Path("/content/server.log").read_text(errors="replace")[-3000:])
    sys.exit(1)


def main():
    ensure_model()
    binary = ensure_llama()
    stop_old()
    start_server(binary)
    print("OK : llama-server écoute sur 127.0.0.1:%d (alias: %s)" % (PORT, ALIAS))


if __name__ == "__main__":
    main()
