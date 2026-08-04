# commands/registry.py
from core.config import logger

_COMMAND_REGISTRY = []


def comando(keywords):
    def decorator(func):
        _COMMAND_REGISTRY.append((keywords, func.__name__))
        return func
    return decorator


class CommandDispatcher:
    def __init__(self, modules):
        # modules será una lista de clases de herramientas [SystemFunctions(), ToolFunctions()]
        self.modules = modules

    def process(self, text):
        text_lower = text.lower().strip()
        for keywords, func_name in _COMMAND_REGISTRY:
            if any(word in text_lower for word in keywords):
                for module in self.modules:
                    if hasattr(module, func_name):
                        logger.info(
                            f"⚡ Orden nativa interceptada: {func_name}")
                        func = getattr(module, func_name)
                        return func(text_lower)
        return None
