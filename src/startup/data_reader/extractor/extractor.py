from typing import Protocol

class Extractor(Protocol):
    '''
    Defines the interface for a basic textual extractor
    '''
    def get_text(self) -> str: ...


class PDFExtractor:
    '''
    Implementation of the Extractor Protocol for a PDF Extractor
    '''
    def get_text(self) -> str:
        return ""


class WordExtractor:
    '''
    Implementation of the Extractor Protocol for a Word Extractor
    '''
    def get_text(self) -> str:
        return ""


class TextExtractor:
    '''
    Implementation of the Extractor Protocol for a Text Extractor
    '''
    def get_text(self) -> str:
        return ""