from typing import Protocol

class Extractor(Protocol):
    '''
    Defines the interface for a basic textual extractor
    '''
    def get_text(self) -> str: ...


class PDFExtractor:
    '''
    Implementation of the Extractor Protocol for a pdf Extractor
    '''
    def get_text(self) -> str:
        return ""


class WordExtractor:
    '''
    Implementation of the Extractor Protocol for a word Extractor
    '''
    def get_text(self) -> str:
        return ""


class TextExtractor:
    '''
    Implementation of the Extractor Protocol for a text Extractor
    '''
    def get_text(self) -> str:
        return ""