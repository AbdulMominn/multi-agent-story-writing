import re
import time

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

        self.path_appendix = path_appendix

        self.paths_file = self.storage_path / "paths.txt"

        super().__init__(self.storage_path, self.engineering_path, self.path_appendix)
        Path(self.storage_path).mkdir(parents=True, exist_ok=True)




    def generate(self, parameters: RequestParameters, llm_input="", mode="character"):

        """
        Executes the method for generating requested info
        mode: character
        """

        if mode == "character":
            self.generate_character(parameters)
        else:
            raise AttributeError("Mode not supported")




    def character_loop(self, parameters: RequestParameters):

        print()
        print("Character Agent: Generating characters...")

        # Add the plot
        path_plot = self.path_appendix / Path(os.getenv("STORAGE_PLOT") + os.getenv("STORAGE_PLOT_PLOT_DIR") + "/paths.txt")
        with open(path_plot, "r", encoding="utf-8") as f:
            line = f.readline().strip()

        plot_path = Path(self.path_appendix + line.split("=", 1)[1])

        with open(plot_path, "r", encoding="utf-8") as f:
            plot = f.read()

        # Get The characters
        path_char = self.path_appendix / Path(os.getenv("STORAGE_PLOT") + os.getenv("STORAGE_PLOT_CHARACTERS_DIR") + "/paths.txt")
        with open(path_char, "r", encoding="utf-8") as f:
            lines = [c.strip() for c in f.read().splitlines() if c.strip()]

        character_paths = [line.split("=", 1)[1] for line in lines]

        for line in character_paths:
            with open(self.path_appendix / Path(line), "r", encoding="utf-8") as f:
                character = f.read()

            self.generate_character(parameters, character, plot)

            time.sleep(5)





    def generate_character(self, parameters: RequestParameters):
        """
        Generates the character and saves them
        """

        print()
        print("Character Agent: Generating characters...")

        path_get = Path(self.path_appendix + os.getenv("ENGINEERING_PLOT_DIR")) / os.getenv("ENGINEERING_PLOT_DECIDE_INFO_SCENE")
        path_describe = self.engineering_path

        # Load the prompt template
        with open(path_get, "r", encoding="utf-8") as f:
            template_get = f.read()

        # Add the plot
        path_plot = Path(self.path_appendix + os.getenv("STORAGE_PLOT") + os.getenv("STORAGE_PLOT_PLOT_DIR") + "/paths.txt")
        with open(path_plot, "r", encoding="utf-8") as f:
            line = f.readline().strip()

        plot_path = Path(self.path_appendix + line.split("=", 1)[1])

        with open(plot_path, "r", encoding="utf-8") as f:
            plot = f.read()

        prompt_get = template_get.replace("{plot}", plot)

        response = ollama.generate(model=parameters.model_name, prompt=prompt_get)

        output_text_get = response.get("response", "").strip()
        # print(output_text_get)

        print()
        print("Character Agent: Checking Characters...")

        prompt_check = """Check if the list of characters has any repeats/duplicates. If there are any - delete or merge them. Do not do anything else. Do NOT add any new characters or entries - only delete. Return the list in the same format. Do not add any commentary or formatting. The output should start and end with the list of characters, Do not say add anything before or after. Do not add any explanation or additional lines.
                The Story Outline (gives the context of the characters):
                {plot}

                The Character List:
                {list}
                """

        prompt_check = prompt_check.replace("{plot}", plot)
        prompt_check = prompt_check.replace("{list}", output_text_get)

        response = ollama.generate(model=parameters.model_name, prompt=prompt_check)

        output_text_check = response.get("response", "").strip()
        # print(output_text_check)

        time.sleep(5)

        characters = [c.strip() for c in output_text_check.splitlines() if c.strip()]

        # Load the prompt template
        with open(path_describe, "r", encoding="utf-8") as f:
            template_describe = f.read()

        # Add the info provided by user to the prompt
        prompt_describe = template_describe.replace("{plot}", plot)

        print()
        print("Plot Agent: Generating character descriptions...")

        for line in characters:
            # print(line)
            # print()

            prompt_describe_loop = prompt_describe.replace("{character}", line)

            response_describe = ollama.generate(model=parameters.model_name, prompt=prompt_describe_loop)

            output_text_describe = response_describe.get("response", "").strip()
            # print(output_text_describe)

            time.sleep(5)

            # Extract story name from "Text: [name]"
            name_line = next((line for line in output_text_describe.splitlines() if "Character Name:" in line), None)

            if not name_line:
                raise ValueError("Story name not found in text")

            character_name = name_line.replace("Character Name:", "").strip()

            dirpath = self.storage_path

            self.save_output(output_text_describe, dirpath=dirpath, filename=character_name)




    def save_output(self, output, dirpath, filename):
        print()

        print("Character Agent: Saving the File.")

        # Create the filename
        file = f"{filename.replace(' ', '_')}.txt"
        file = file.strip()
        file = re.sub(r'[\\/:*?"<>|]', '', file)  # remove invalid Windows chars
        file = re.sub(r'\s+', '_', file)  # spaces -> underscores
        file = file.rstrip('. ')

        file_path = dirpath / file

        # Save the text
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(output)

        # Append path to paths.txt
        with open(self.paths_file, "a", encoding="utf-8") as f:
            # Remove the appendix prefix
            if str(file_path).startswith(self.path_appendix):
                original_path = Path(str(file_path)[len(self.path_appendix):])
            else:
                original_path = file_path

            f.write(f"{filename}={original_path}\n")

        return file_path
