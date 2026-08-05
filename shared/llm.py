import json

from shared.constants import MODEL_NAME


class LocalLLM:
    """Real local Transformers inference; no mock response or rule-based fallback."""

    def __init__(self):
        try:
            from transformers import AutoModelForCausalLM, AutoTokenizer, pipeline
        except ImportError as exc:
            raise RuntimeError("Chưa cài transformers/torch. Hãy chạy pip install -r requirements.txt.") from exc
        # Resolve the cached snapshot to a filesystem path first. Passing a local
        # path avoids Transformers' optional online model metadata lookup.
        from huggingface_hub import snapshot_download
        model_path = snapshot_download(MODEL_NAME, local_files_only=True)
        self.tokenizer = AutoTokenizer.from_pretrained(model_path, local_files_only=True)
        model = AutoModelForCausalLM.from_pretrained(model_path, local_files_only=True)
        self.generator = pipeline("text-generation", model=model, tokenizer=self.tokenizer, device=-1)

    def generate(self, instruction, max_new_tokens=120):
        messages = [
            {"role": "system", "content": "Bạn là agent điều tra thương mại điện tử. Chỉ trả lời ngắn gọn, không bịa số liệu."},
            {"role": "user", "content": instruction},
        ]
        prompt = self.tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        result = self.generator(prompt, max_new_tokens=max_new_tokens, do_sample=False, return_full_text=False)[0]["generated_text"]
        return result.strip()

    def classify_intent(self, message):
        return self.generate(
            "Phân loại yêu cầu sau thành đúng một nhãn: delivery_delay, payment, cancellation, unavailable, general. "
            f"Chỉ in nhãn. Yêu cầu: {message}", max_new_tokens=12
        )

    def narrate(self, facts):
        return self.generate("Viết một câu tóm tắt điều tra dựa trên facts JSON sau, không thêm số liệu mới:\n" + json.dumps(facts, ensure_ascii=False), 80)
