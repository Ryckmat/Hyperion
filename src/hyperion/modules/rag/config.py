"""Configuration du RAG, dérivée de `hyperion.settings`."""

from hyperion.settings import DATA_DIR, settings


def get_optimal_device():
    """Détection automatique GPU/CPU avec fallback intelligent."""
    try:
        import torch

        # Vérifier si CUDA est disponible
        if not torch.cuda.is_available():
            return "cpu"

        try:
            import nvidia_ml_py3 as nvml

            # Vérifier mémoire GPU disponible
            nvml.nvmlInit()
            device_count = nvml.nvmlDeviceGetCount()

            for i in range(device_count):
                handle = nvml.nvmlDeviceGetHandleByIndex(i)
                mem_info = nvml.nvmlDeviceGetMemoryInfo(handle)

                # Si moins de 2GB libre, utiliser CPU
                free_gb = mem_info.free / (1024**3)
                if free_gb < 2.0:
                    print(f"🚨 GPU {i}: Seulement {free_gb:.1f}GB libre, fallback CPU")
                    return "cpu"

            return "cuda"

        except ImportError:
            # nvidia-ml-py3 non disponible, utiliser simple détection
            print("⚠️ nvidia-ml-py3 non disponible, détection simple GPU")
            return "cuda" if torch.cuda.device_count() > 0 else "cpu"

    except Exception as e:
        print(f"⚠️ Erreur détection GPU: {e}, fallback CPU")
        return "cpu"


QDRANT_HOST = settings.qdrant_host
QDRANT_PORT = settings.qdrant_port
QDRANT_COLLECTION = settings.qdrant_collection

EMBEDDING_MODEL = settings.embedding_model
EMBEDDING_DEVICE = (
    get_optimal_device() if settings.embedding_device == "auto" else settings.embedding_device
)
EMBEDDING_DIM = settings.embedding_dim

OLLAMA_BASE_URL = settings.ollama_base_url
OLLAMA_MODEL = settings.ollama_model
LLM_TEMPERATURE = settings.llm_temperature
LLM_MAX_TOKENS = settings.llm_max_tokens
LLM_TOP_K = settings.llm_top_k

REPOS_DIR = DATA_DIR / "repositories"

QUERY_PROMPT_TEMPLATE = """{context}

Q: {question}
A:"""
