import json
import logging
import os
import subprocess
import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen
from urllib.parse import urlsplit, urlunsplit

logger = logging.getLogger("MonAgent.LocalServer")


class LocalServerManager:

    def __init__(self):
        home = Path.home()

        self.executable = Path(os.getenv(
            "LOCAL_LLM_SERVER",
            str(home / "llama.cpp/build/bin/llama-server")
        )).expanduser()

        self.model = Path(os.getenv(
            "LOCAL_LLM_MODEL_PATH",
            str(home / "models/qwen2.5-0.5b-instruct-q4_k_m.gguf")
        )).expanduser()

        self.base_url = os.getenv(
            "LOCAL_LLM_BASE_URL",
            "http://127.0.0.1:8080/v1"
        ).rstrip("/")

        parsed = urlsplit(self.base_url)

        if (
            parsed.scheme != "http"
            or parsed.hostname != "127.0.0.1"
            or parsed.username is not None
            or parsed.password is not None
            or parsed.query
            or parsed.fragment
            or not parsed.path.rstrip("/").endswith("/v1")
        ):
            raise ValueError(
                "LOCAL_LLM_BASE_URL doit utiliser "
                "http://127.0.0.1:<port>/v1."
            )

        url_port = parsed.port or 80
        self.port = int(os.getenv("LOCAL_LLM_PORT", str(url_port)))

        if not 1 <= self.port <= 65535:
            raise ValueError("LOCAL_LLM_PORT invalide.")

        if self.port != url_port:
            raise ValueError(
                "LOCAL_LLM_PORT doit correspondre au port de "
                "LOCAL_LLM_BASE_URL."
            )

        self.context = int(os.getenv("LOCAL_LLM_CONTEXT", "512"))
        self.threads = int(os.getenv("LOCAL_LLM_THREADS", "1"))

        if self.context < 1 or self.threads < 1:
            raise ValueError("Contexte et nombre de threads doivent être positifs.")

        self.process = None
        self.log_handle = None

    def _models_url(self):
        return self.base_url + "/models"

    def is_ready(self):
        """Vérifie que l'API OpenAI locale expose au moins un modèle."""
        try:
            with urlopen(self._models_url(), timeout=2) as response:
                if response.status != 200:
                    return False

                payload = json.loads(response.read().decode("utf-8"))

                return (
                    isinstance(payload, dict)
                    and isinstance(payload.get("data"), list)
                    and len(payload["data"]) > 0
                )

        except (OSError, URLError, ValueError, UnicodeDecodeError):
            return False

    def start(self, timeout=60):
        if self.is_ready():
            logger.info("Serveur llama.cpp déjà actif.")
            return False

        if not self.executable.is_file():
            raise FileNotFoundError(
                f"Exécutable llama-server introuvable : {self.executable}"
            )

        if not os.access(self.executable, os.X_OK):
            raise PermissionError(
                f"llama-server non exécutable : {self.executable}"
            )

        if not self.model.is_file():
            raise FileNotFoundError(
                f"Modèle GGUF introuvable : {self.model}"
            )

        log_path = Path(__file__).resolve().parent.parent
        log_path = log_path / "logs" / "llama-server.log"
        log_path.parent.mkdir(parents=True, exist_ok=True)

        command = [
            str(self.executable),
            "-m", str(self.model),
            "-c", str(self.context),
            "-t", str(self.threads),
            "-b", "64",
            "-ub", "32",
            "--host", "127.0.0.1",
            "--port", str(self.port),
        ]

        self.log_handle = open(log_path, "a", encoding="utf-8")

        try:
            self.process = subprocess.Popen(
                command,
                stdin=subprocess.DEVNULL,
                stdout=self.log_handle,
                stderr=subprocess.STDOUT,
                start_new_session=True,
            )
        except Exception:
            self.log_handle.close()
            self.log_handle = None
            raise

        logger.info("Démarrage de llama-server (PID %s).", self.process.pid)

        deadline = time.monotonic() + timeout

        while time.monotonic() < deadline:
            if self.is_ready():
                logger.info("Serveur llama.cpp prêt.")
                return True

            if self.process.poll() is not None:
                self._close_log()
                raise RuntimeError(
                    "llama-server s'est arrêté pendant son démarrage. "
                    f"Consulte {log_path}"
                )

            time.sleep(0.5)

        self.stop()
        raise TimeoutError(
            f"llama-server n'est pas prêt après {timeout} secondes."
        )

    def _close_log(self):
        if self.log_handle is not None:
            self.log_handle.close()
            self.log_handle = None

    def stop(self):
        if self.process is None:
            return

        if self.process.poll() is None:
            logger.info("Arrêt de llama-server (PID %s).", self.process.pid)
            self.process.terminate()

            try:
                self.process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait(timeout=5)

        self.process = None
        self._close_log()

    def close(self):
        self.stop()
