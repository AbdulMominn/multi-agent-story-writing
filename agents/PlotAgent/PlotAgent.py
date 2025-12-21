import re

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

        self.path_appendix = path_appendix

        super().__init__(self.storage_path, self.engineering_path, self.path_appendix)
        Path(self.storage_path).mkdir(parents=True, exist_ok=True)




    def generate(self, parameters: RequestParameters, llm_input = "", mode = "plot"):
        """
        Executes the method for generating requested info
        mode: plot | get_characters | summarize_scenes
        """

        if mode == "plot":
            self.generate_plot(parameters)
        elif mode == "get_characters":
            self.get_characters(parameters)
        elif mode == "summarize_scenes":
            self.summarize_plot(parameters)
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
        #print(output_text)

        time.sleep(5)



        # Extract story name from "Text: [name]"
        name_line = next((line for line in output_text.splitlines() if "Story Name:" in line), None)

        if not name_line:
            raise ValueError("Story name not found in text")

        story_name = name_line.replace("Story Name:", "").strip()

        dirpath = self.storage_path / os.getenv("STORAGE_PLOT_PLOT_DIR")

        self.save_output(output_text, dirpath=dirpath, filename=story_name)




    def get_characters(self, parameters: RequestParameters):
        """
        Finds the characters, summarizes them.
        """

        print()
        print("Plot Agent: Finding Characters...")

        path_get = self.engineering_path / os.getenv("ENGINEERING_PLOT_DECIDE_INFO_SCENE")
        path_describe = self.engineering_path / os.getenv("ENGINEERING_PLOT_DESCRIBE_CHARACTERS_FILE")

        # Load the prompt template
        with open(path_get, "r", encoding="utf-8") as f:
            template_get = f.read()

        # Add the plot
        path_plot = self.storage_path / Path(os.getenv("STORAGE_PLOT_PLOT_DIR") + "/paths.txt")
        with open(path_plot, "r", encoding="utf-8") as f:
            line = f.readline().strip()

        plot_path = Path(self.path_appendix + line.split("=", 1)[1])

        with open(plot_path, "r", encoding="utf-8") as f:
            plot = f.read()

        prompt_get = template_get.replace("{plot}", plot)



        response = ollama.generate(model=parameters.model_name, prompt=prompt_get)

        output_text_get = response.get("response", "").strip()
        #print(output_text_get)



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
        #print(output_text_check)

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
            #print(line)
            #print()

            prompt_describe_loop = prompt_describe.replace("{character}", line)

            response_describe = ollama.generate(model=parameters.model_name, prompt=prompt_describe_loop)

            output_text_describe = response_describe.get("response", "").strip()
            #print(output_text_describe)

            time.sleep(5)

            # Extract story name from "Text: [name]"
            name_line = next((line for line in output_text_describe.splitlines() if "Character Name:" in line), None)

            if not name_line:
                raise ValueError("Story name not found in text")

            character_name = name_line.replace("Character Name:", "").strip()

            dirpath = self.storage_path / os.getenv("STORAGE_PLOT_CHARACTERS_DIR")

            self.save_output(output_text_describe, dirpath=dirpath, filename=character_name)




    def summarize_plot(self, parameters: RequestParameters):
        """
        Summarizes the plot, picks the characters outline.
        """

        print()
        print("Plot Agent: Finding Scenes...")

        prompt_find = """Make a list of Scene Names based from Story Outline. Do not use any formatting, only plain text. Do not add any commentary. Do not do anything else. The output should start and end with the list of scenes, Do not say add anything before or after. Do not add any explanation or additional lines.
        All the Scene Names should be the ones defined in the Story Outline, they are defined with the numbers. Don NOT create any new scenes, divide the scenes or change their names.
        Formatting:
        [Scene number]. [Scene Name]
        [Scene number]. [Scene Name]
        ...
        Example Input:
        \"\"\"
        Story Name: The Hollow Choir

        Story outline:
        1. The Start:
        - Some event...
        - Some Event...
        ...
        2. The Adventure Begins
        - Some event...
        - Some Event...
        ...
        3. The New Friend
        - Some event...
        - Some Event...
        ...
        4. The Final Battle
        - Some event...
        - Some Event...
        ...
        Themes/Seeds for Expansion:
        - Some idea...
        ...
        \"\"\"
        Example Output:
        \"\"\"
        1. The Start
        2. The Adventure Begins
        3. The New Friend
        4. The Final Battle
        \"\"\"
        
        Story Outline:
        {plot}
        """

        # Add the plot
        path_plot = self.storage_path / Path(os.getenv("STORAGE_PLOT_PLOT_DIR") + "/paths.txt")
        with open(path_plot, "r", encoding="utf-8") as f:
            line = f.readline().strip()

        plot_path = Path(self.path_appendix + line.split("=", 1)[1])

        with open(plot_path, "r", encoding="utf-8") as f:
            plot = f.read()

        prompt_find = prompt_find.replace("{plot}", plot)



        response = ollama.generate(model=parameters.model_name, prompt=prompt_find)

        output_text_find = response.get("response", "").strip()
        #print(output_text_find)

        time.sleep(5)



        scenes = [c.strip() for c in output_text_find.splitlines() if c.strip()]

        print()
        print("Plot Agent: Summarizing the plot...")

        path_summary = self.engineering_path / os.getenv("ENGINEERING_PLOT_SUMMARIZE_SCENES_FILE")

        # Load the prompt template
        with open(path_summary, "r", encoding="utf-8") as f:
            template_summary = f.read()

        # Convert RequestParameters to a dict and then string for the prompt
        max_characters_for_the_final_story = str(parameters.length)

        # Add the info provided by user to the prompt
        prompt = template_summary.replace("{length}", max_characters_for_the_final_story)
        prompt = prompt.replace("{plot}", plot)

        for line in scenes:
            #print()
            #print(line)
            prompt_loop = prompt.replace("{scene}", line)

            response = ollama.generate(model=parameters.model_name, prompt=prompt_loop)

            output_text = response.get("response", "").strip()
            #print(output_text)

            time.sleep(5)

            # Extract story name from "Text: [name]"
            name_line = next((line for line in output_text.splitlines() if "Scene" in line), None)

            if not name_line:
                raise ValueError("Story name not found in text")

            story_name = name_line.strip()

            dirpath = self.storage_path / os.getenv("STORAGE_PLOT_SCENES_DIR")

            self.save_output(output_text, dirpath=dirpath, filename=story_name)

    def save_output(self, output, dirpath, filename):

        print()
        print("Plot Agent: Saving the file.")

        # Create the filename
        file = f"{filename.replace(' ', '_')}.txt"
        file = file.strip()
        file = re.sub(r'[\\/:*?"<>|]', '', file)  # remove invalid Windows chars
        file = re.sub(r'\s+', '_', file)  # spaces -> underscores
        file = file.rstrip('. ')

        file_path = dirpath / file

        # Save the character text
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(output)

            f.flush()  # flush Python internal buffer
            os.fsync(f.fileno())

        paths_file = Path(dirpath / "paths.txt")
        # Append path to paths.txt
        with open(paths_file, "a", encoding="utf-8") as f:
            # Remove the appendix prefix
            if str(file_path).startswith(self.path_appendix):
                original_path = Path(str(file_path)[len(self.path_appendix):])
            else:
                original_path = file_path

            f.write(f"{filename}={original_path}\n")

            f.flush()  # flush Python internal buffer
            os.fsync(f.fileno())

        return file_path
