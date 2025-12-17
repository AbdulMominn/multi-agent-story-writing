import ollama
import os
import json
from pathlib import Path
from agents.Base import Agent, RequestParameters


class CharacterAgent(Agent):
    def __init__(self, storage_path=os.getenv("STORAGE_CHARACTER"),
                 engineering_path=os.getenv("ENGINEERING_CHARACTER")):
        project_root = Path(__file__).resolve().parents[2]

        self.storage_path = Path(project_root / storage_path)
        self.engineering_path = Path(project_root / engineering_path)
        super().__init__(self.storage_path, self.engineering_path)
        Path(self.storage_path).mkdir(parents=True, exist_ok=True)

    def generate(self, parameters: RequestParameters, llm_input):

        """
        Generates the character and saves them
        """

        # Load the prompt template
        with open(self.engineering_path, "r", encoding="utf-8") as f:
            template = f.read()

        # Convert RequestParameters to a dict and then string for the prompt
        request_dict = {
            "genre": parameters.genre,
            "tone": parameters.tone,
            "length": parameters.length,
            "main_idea": parameters.main_idea
        }
        request_str = json.dumps(request_dict, indent=2)

        # Add the info provided by user to the prompt
        prompt = template.replace("{user_request}", request_str)

        #Add the LLM input (character idea here)
        prompt = prompt.replace("{character_idea}", llm_input)

        response = ollama.generate(model=parameters.model_name, prompt=prompt)

        output_text = response.get("response", "").strip()
        print(output_text)

    def save_output(self, output, filename):

        paths_file = self.storage_path / "paths.txt"

        # Delete all files in the folder except paths.txt
        # Used here only for the time being
        # Should be used at the very start of the whole system running
        for file in self.storage_path.iterdir():
            if file.is_file() and file.name != "paths.txt":
                file.unlink()

        with open(paths_file, "w", encoding="utf-8") as f:
            pass

        # Extract character name from "Text: [name]"
        name_line = next((line for line in output.splitlines() if line.startswith("Text:")), None)

        if not name_line:
            raise ValueError("Character name not found in text")

        character_name = name_line.replace("Text:", "").strip()

        # Create the filename
        filename = f"{character_name.replace(' ', '_')}.txt"
        file_path = self.storage_path / filename

        # Save the character text
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(output)

        # Append path to paths.txt
        with open(paths_file, "a", encoding="utf-8") as f:
            f.write(f"{character_name}={file_path}\n")

        return file_path