from typing import Dict, Type
from app.core.processor import TextProcessor
from app.processors.noun_capitalizer import NounCapitalizer
from app.processors.noun_frequency import NounFrequencyProcessor


class ProcessorRegistry:
    _registry: Dict[str, Type[TextProcessor]] = {
        "noun_capitalizer": NounCapitalizer,
        "noun_frequency": NounFrequencyProcessor,
    }

    @classmethod
    def get_processor(cls, name: str, **kwargs) -> TextProcessor:
        """
        Get a processor instance by name.

        Args:
            name: Name of the processor.
            **kwargs: Arguments to pass to the processor constructor.
        """
        if name not in cls._registry:
            raise ValueError(
                f"Unknown processor: {name}. Available: {list(cls._registry.keys())}"
            )
        return cls._registry[name](**kwargs)

    @classmethod
    def list_processors(cls):
        return list(cls._registry.keys())
