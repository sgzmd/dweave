from abc import ABC, abstractmethod
from typing import List


class TextProcessor(ABC):
    """
    Abstract base class for text processors.
    """

    @abstractmethod
    def process(self, text: str) -> str:
        """
        Process the given text and return the result.

        Args:
            text: The input text string.

        Returns:
            The processed text string.
        """
        pass

    def finish(self) -> None:
        """
        Called after all processing is complete.
        Useful for reporting or cleanup.
        """
        pass


class ProcessorPipeline:
    """
    A pipeline allowing sequential application of multiple TextProcessors.
    """

    def __init__(self):
        self._processors: List[TextProcessor] = []

    def add_processor(self, processor: TextProcessor) -> None:
        """
        Register a new processor to the pipeline.

        Args:
            processor: An instance of TextProcessor to add.
        """
        self._processors.append(processor)

    def apply(self, text: str) -> str:
        """
        Apply all registered processors to the text sequentially.

        Args:
            text: Information to process.

        Returns:
            Processed text.
        """
        if text is None:
            return ""

        result = text
        for processor in self._processors:
            result = processor.process(result)
        return result

    def finish(self) -> None:
        """
        Call finish on all registered processors.
        """
        for processor in self._processors:
            processor.finish()
