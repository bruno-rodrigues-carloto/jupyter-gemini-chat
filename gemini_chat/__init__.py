"""Chat flutuante do Gemini para Jupyter Notebook."""

from .assistant import iniciar_chat, parar_chat

__version__ = "0.2.0"
__all__ = ["iniciar_chat", "parar_chat", "__version__"]
