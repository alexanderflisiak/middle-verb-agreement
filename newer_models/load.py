"""Load the three newer models in float32 on the CPU, from models_cache/<name>/.

Gemma 4 E2B does not fit into 15 GB as a whole. Its per-layer embedding table (262144 x 8960)
is therefore kept in bfloat16, the type it is stored in, and each looked-up row is converted to
float32. The conversion is exact, so the result equals a float32 table. Vision and audio parts
are not loaded.
"""
import torch
import torch.nn.functional as F
from transformers import AutoConfig, AutoModelForCausalLM, AutoTokenizer, Gemma4ForCausalLM


class Tokenizer:
    """The tokenizer's default beginning for a prompt, nothing added to a scored word (which is
    passed with a leading space). For the eight models of the main study and for Olmicro and
    Qwen3.5 the default adds nothing; Gemma 4 adds <bos>. bos=False drops it (sensitivity run)."""

    def __init__(self, folder, bos=True):
        self.tok, self.bos = AutoTokenizer.from_pretrained(folder, trust_remote_code=False), bos

    def __call__(self, text, add_special_tokens=False):
        return self.tok(text, add_special_tokens=self.bos and not text.startswith(" "))


def load(name, folder):
    remote = name == "olmicro"  # model code ships with the pinned revision (read before running)
    low = name == "gemma4"
    cls, extra = AutoModelForCausalLM, {}
    if low:  # the text model only; its weights are named model.language_model.* in the checkpoint
        cls = Gemma4ForCausalLM
        extra = dict(config=AutoConfig.from_pretrained(folder).text_config,
                     key_mapping={r"^model\.language_model\.": "model."})
    model, info = cls.from_pretrained(folder, dtype=torch.bfloat16 if low else torch.float32,
                                      trust_remote_code=remote, output_loading_info=True, **extra)
    assert not info["missing_keys"] and not info["mismatched_keys"], info
    if low:
        table = model.model.embed_tokens_per_layer
        for key, p in model.named_parameters():
            if p is not table.weight:
                p.data = p.data.float()
        for module in model.modules():
            for key, b in module._buffers.items():
                if b is not None and b.is_floating_point():
                    module._buffers[key] = b.float()
            if hasattr(module, "scalar_embed_scale"):  # rounded if it had been made in bfloat16
                module.embed_scale = torch.tensor(module.scalar_embed_scale, dtype=torch.float32)
        table.forward = lambda ids: F.embedding(ids, table.weight, table.padding_idx).float() * table.embed_scale
    return model.eval(), info
