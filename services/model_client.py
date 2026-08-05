import os
import threading
from shared.constants import MODEL_NAME

class ModelClient:
    """Optional local Transformers client. Facts and decisions never depend on it."""
    def __init__(self, enabled=True, timeout_seconds=8):
        self.enabled, self._pipe = enabled, None
        self.timeout_seconds, self._attempted = timeout_seconds, False
    def _load(self):
        if self._pipe is None:
            from transformers import pipeline
            # Qwen is a PyTorch causal LM. Explicitly selecting pt prevents an
            # installed TensorFlow runtime from being selected by pipeline().
            os.environ.setdefault("HF_HUB_DOWNLOAD_TIMEOUT", str(self.timeout_seconds))
            os.environ.setdefault("HF_HUB_ETAG_TIMEOUT", str(self.timeout_seconds))
            self._pipe = pipeline("text-generation", model=MODEL_NAME, framework="pt", device=-1)
    def _generate(self, prompt, result):
        try:
            self._load()
            result.append(self._pipe(prompt, max_new_tokens=80, do_sample=False)[0]["generated_text"])
        except Exception as exc:
            result.append("")
    def narrate(self, prompt: str) -> str:
        if not self.enabled or self._attempted: return ""
        self._attempted = True
        result = []
        worker = threading.Thread(target=self._generate, args=(prompt, result), daemon=True)
        worker.start(); worker.join(self.timeout_seconds)
        return result[0] if result else ""
