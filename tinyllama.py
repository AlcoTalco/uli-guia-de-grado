from functools import lru_cache
from threading import Lock

MODEL_ID = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"
_generation_lock = Lock()


@lru_cache(maxsize=1)
def _load():
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    gpu = torch.cuda.is_available()
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID, local_files_only=True)
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_ID,
        local_files_only=True,
        torch_dtype=torch.float16 if gpu else torch.float32,
        device_map="auto" if gpu else None,
    ).eval()
    return torch, tokenizer, model


def choose(question, options):
    """Choose a listed format. Only the approved letter can leave the model."""
    labels = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"[:len(options)]
    candidates = "\n".join(f"{label}. {option}" for label, option in zip(labels, options))
    with _generation_lock:
        torch, tokenizer, model = _load()
        messages = [
            {"role": "system", "content": "Elige el mejor enfoque permitido para responder. Escribe solo la letra de una opción."},
            {"role": "user", "content": f"Consulta: {question}\nEnfoques permitidos:\n{candidates}\nLetra:"},
        ]
        inputs = tokenizer.apply_chat_template(
            messages, tokenize=True, add_generation_prompt=True,
            return_dict=True, return_tensors="pt",
        ).to(model.device)
        input_tokens = inputs["input_ids"].shape[-1]
        if input_tokens >= model.config.max_position_embeddings:
            raise ValueError("La consulta supera el contexto de TinyLlama.")
        token_ids = [tokenizer.encode(label, add_special_tokens=False)[-1] for label in labels]
        with torch.inference_mode():
            logits = model(**inputs, use_cache=False).logits[0, -1, token_ids]
        return logits.argmax().item(), {"entrada": input_tokens, "salida": 1}


def experiment(questions, temperatures):
    with _generation_lock:
        torch, tokenizer, model = _load()
        for question in questions:
            inputs = tokenizer.apply_chat_template(
                [
                    {"role": "system", "content": "Responde en español, en tres frases breves."},
                    {"role": "user", "content": question},
                ],
                tokenize=True, add_generation_prompt=True,
                return_dict=True, return_tensors="pt",
            ).to(model.device)
            count = inputs["input_ids"].shape[-1]
            for temperature in temperatures:
                torch.manual_seed(2026)
                with torch.inference_mode():
                    output = model.generate(
                        **inputs, max_new_tokens=85, do_sample=True, top_p=0.95,
                        temperature=temperature, pad_token_id=tokenizer.eos_token_id,
                    )[0][count:]
                reason = "límite de salida" if len(output) == 85 else "fin de secuencia"
                yield question, temperature, count, len(output), tokenizer.decode(
                    output, skip_special_tokens=True
                ).strip(), reason

