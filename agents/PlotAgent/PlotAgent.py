import ollama
import os
import json
from pathlib import Path
from agents.Base import Agent, RequestParameters
import time


class PlotAgent(Agent):
    def __init__(self, storage_path=os.getenv("STORAGE_PLOT"),
                 engineering_path=os.getenv("ENGINEERING_PLOT_DIR"),
                 path_appendix=""):
        self.storage_path = Path(path_appendix + storage_path)
        self.engineering_path = Path(path_appendix + engineering_path)

        super().__init__(self.storage_path, self.engineering_path)
        Path(self.storage_path).mkdir(parents=True, exist_ok=True)




    def generate(self, parameters: RequestParameters, llm_input = "", mode = "plot"):
        """
        Executes the method for generating requested info
        mode: plot | get_characters
        """

        if mode == "plot":
            self.generate_plot(parameters)
        elif mode == "get_characters":
            self.get_characters(parameters, llm_input)
        else:
            raise AttributeError("Mode not supported")




    def generate_plot(self, parameters: RequestParameters):
        """
        Generates the plot outline.
        """
        print()
        print("Plot Agent: Generating the plot outline.")

        path = self.engineering_path / os.getenv("ENGINEERING_PLOT_PLOT_FILE")

        # Load the prompt template
        with open(path, "r", encoding="utf-8") as f:
            template = f.read()

        # Convert RequestParameters to a dict and then string for the prompt
        request_dict = {
            "genre": parameters.genre,
            "tone": parameters.tone,
            "writing_style": parameters.writing_style,
            "main_idea": parameters.main_idea,
            "max_characters_for_the_final_story": parameters.length
        }

        request_str = json.dumps(request_dict, indent=2)

        # Add the info provided by user to the prompt
        prompt = template.replace("{user_request}", request_str)



        response = ollama.generate(model=parameters.model_name, prompt=prompt)

        output_text = response.get("response", "").strip()
        print(output_text)



        # Extract story name from "Text: [name]"
        name_line = next((line for line in output_text.splitlines() if "Story Name:" in line), None)

        if not name_line:
            raise ValueError("Story name not found in text")

        story_name = name_line.replace("Story Name:", "").strip()

        dirpath = self.storage_path / os.getenv("STORAGE_PLOT_PLOT_DIR")

        self.save_output(output_text, dirpath=dirpath, filename=story_name)




    def get_characters(self, parameters: RequestParameters, plot):
        """
        Finds the characters, summarizes them.
        Summarizes the plot, picks the characters outline.
        """
        print()
        print("Plot Agent: Finding Characters...")

        path_get = self.engineering_path / os.getenv("ENGINEERING_PLOT_DECIDE_INFO_SCENE")
        path_describe = self.engineering_path / os.getenv("ENGINEERING_PLOT_DESCRIBE_CHARACTERS_FILE")

        # Load the prompt template
        with open(path_get, "r", encoding="utf-8") as f:
            template_get = f.read()

        request_str = plot

        # Add the info provided by user to the prompt
        prompt_get = template_get.replace("{plot}", request_str)



        response = ollama.generate(model=parameters.model_name, prompt=prompt_get)

        output_text_get = response.get("response", "").strip()
        print(output_text_get)

        time.sleep(5)



        print()
        print("Plot Agent: Checking Characters...")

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
        print(output_text_check)



        characters = [c.strip() for c in output_text_check.splitlines() if c.strip()]

        for line in characters:
            print()
            print("Plot Agent: Generating character description...")
            print(line)
            print()

            # Load the prompt template
            with open(path_describe, "r", encoding="utf-8") as f:
                template_describe = f.read()

            # Add the info provided by user to the prompt
            prompt_describe = template_describe.replace("{plot}", plot)

            prompt_describe = prompt_describe.replace("{character}", line)

            response_describe = ollama.generate(model=parameters.model_name, prompt=prompt_describe)

            output_text_describe = response_describe.get("response", "").strip()
            print(output_text_describe)

            time.sleep(5)

            # Extract story name from "Text: [name]"
            name_line = next((line for line in output_text_describe.splitlines() if "Character Name:" in line), None)

            if not name_line:
                raise ValueError("Story name not found in text")

            character_name = name_line.replace("Character Name:", "").strip()

            dirpath = self.storage_path / os.getenv("STORAGE_PLOT_CHARACTERS_DIR")

            self.save_output(output_text_describe, dirpath=dirpath, filename=character_name)




    def save_output(self, output, dirpath, filename):

        print()
        print("Plot Agent: Saving the file.")

        # Create the filename
        file = f"{filename.replace(' ', '_')}.txt"
        file_path = dirpath / file

        # Save the character text
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(output)

        paths_file = Path(dirpath / "paths.txt")
        # Append path to paths.txt
        with open(paths_file, "a", encoding="utf-8") as f:
            # Remove the appendix prefix
            if str(file_path).startswith(self.path_appendix):
                original_path = Path(str(file_path)[len(self.path_appendix):])

            f.write(f"{filename}={original_path}\n")

        return file_path
