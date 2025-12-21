from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Optional

@dataclass
class RequestParameters:
    """
    Data class for request parameters provided by the user
    """
    genre: List[str] = "High fantasy, Adventure"  # e.g., "sci-fi", "fantasy", "mystery"
    tone: List[str] = "Serious, Existencial"  # e.g., "mysterious", "humorous", "dark"
    writing_style: str = "Lyric"
    length: int = 1500 # total word count target (1000-1500)
    main_idea: Optional[str] = "The Gnomes go on adventure"  # short description of the story idea
    model_name: str = "ministral-3:8b"


#-------------------------------------------------------------------


class Agent(ABC):

    def __init__(self, storage_path, engineering_path,
                 path_appendix = "" # - the appendix like ../../ to get to the project root (god i hate python file management)
                 ):
        self.storage_path = storage_path # where the generated text is stored
        self.engineering_path = engineering_path # where the prompt engineering files are stored
        self.path_appendix = path_appendix

    @abstractmethod
    def generate(self, parameters: RequestParameters, llm_input: str, mode: str):
        """
        Main method that generates output.
        input_data: dict or path to previous agent output
        Returns: path to output file or output object
        """
        raise NotImplementedError

    @abstractmethod
    def save_output(self, output, dirpath, filename):
        """
        Save the agent output to a file (.txt probably)
        """
        pass
