import ollama
import os
import json
from pathlib import Path
from agents.Base import Agent, RequestParameters


class CharacterAgent(Agent):
    def __init__(self, storage_path=os.getenv("STORAGE_CHARACTER"),
                 engineering_path=os.getenv("ENGINEERING_CHARACTER"),
                 path_appendix=""):
        self.storage_path = Path(path_appendix + storage_path)
        self.engineering_path = Path(path_appendix + engineering_path)

        self.paths_file = self.storage_path / "paths.txt"

        super().__init__(self.storage_path, self.engineering_path)
        Path(self.storage_path).mkdir(parents=True, exist_ok=True)




    def generate(self, parameters: RequestParameters, llm_input, mode="character"):

        """
        Executes the method for generating requested info
        mode: character
        """

        if mode == "character":
            self.generate_character(parameters, llm_input)
        else:
            raise AttributeError("Mode not supported")




    def generate_character(self, parameters: RequestParameters, llm_input):
        """
        Generates the character and saves them
        """

        print()
        print("Character Agent: Generating the character.")

        # Load the prompt template
        with open(self.engineering_path, "r", encoding="utf-8") as f:
            template = f.read()

        # Convert RequestParameters to a dict and then string for the prompt
        request_dict = {
            "genre": parameters.genre,
            "tone": parameters.tone,
            "writing_style": parameters.writing_style,
            "main_idea": parameters.main_idea
        }
        request_str = json.dumps(request_dict, indent=2)

        # Add the info provided by user to the prompt
        prompt = template.replace("{user_request}", request_str)

        # Add the LLM input (character idea here)
        prompt = prompt.replace("{character_idea}", llm_input)



        response = ollama.generate(model=parameters.model_name, prompt=prompt)

        output_text = response.get("response", "").strip()
        # print(output_text)



        # Extract character name from "Text: [name]"
        name_line = next((line for line in output_text.splitlines() if "Name:" in line), None)

        if not name_line:
            raise ValueError("Character name not found in text")

        character_name = name_line.replace("Name:", "").strip()

        self.save_output(output_text, dirpath=self.storage_path, filename=character_name)




    def save_output(self, output, dirpath, filename):
        print()

        print("Character Agent: Saving the File.")

        # Create the filename
        file = f"{filename.replace(' ', '_')}.txt"

        file_path = dirpath / file

        # Save the text
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(output)

        # Append path to paths.txt
        with open(self.paths_file, "a", encoding="utf-8") as f:
            # Remove the appendix prefix
            if str(file_path).startswith(self.path_appendix):
                original_path = Path(str(file_path)[len(self.path_appendix):])

            f.write(f"{filename}={original_path}\n")

        return file_path
