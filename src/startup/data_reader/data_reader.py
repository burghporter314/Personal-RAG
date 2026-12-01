from typing import Protocol
from extractor import Extractor

class DataReader:
    def __init__(self, extractor: Extractor):
        print()
