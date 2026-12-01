import tomllib

from src.data_preparation import DATA_DIRECTORY

class Config:
    def __init__(self):
        '''
        Open the configuration file and read into the class instance
        '''
        with open(DATA_DIRECTORY, 'rb') as f:
            self.data = tomllib.load(f)

    def get_param(self, param):
        '''
        Returns an association with a key associated with self.data
        :param param: The key to look for in the dictionary
        :return: The value associated with the key
        '''
        return self.data[param] if self.data[param] else ""

    def __str__(self):
        return f"{self.data}"