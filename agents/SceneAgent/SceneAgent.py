import re
import time
from dataclasses import dataclass
from typing import List

import ollama
import os
import json
from pathlib import Path
from agents.Base import Agent, RequestParameters
from agents.helpers.Tracer import AgentTracer



    # ---------------------------
    # Scene Agent
    # ---------------------------

class SceneAgent(Agent):
    def __init__(self, storage_path=os.getenv("STORAGE_SCENE"),
                 engineering_path=os.getenv("ENGINEERING_SCENE"),
                 path_appendix = ""):
        if storage_path is None:
            storage_path = "memory/SceneAgent/scene"
        if engineering_path is None:
            engineering_path = "memory/SceneAgent/engineering/CreateScene_prompt.txt"
        if path_appendix is None:
            path_appendix = ""

        self.path_appendix = Path(path_appendix)

        # Set up storage path for saving scene outputs
        self.storage_path = Path(path_appendix + storage_path)
        self.engineering_path = Path(path_appendix + engineering_path)

        # File to keep track of all saved scene paths
        self.paths_file = self.storage_path / "paths.txt"

        # Initialize parent Agent class
        super().__init__(self.storage_path, self.engineering_path, self.path_appendix)
        # Create storage directory if it doesn't exist
        Path(self.storage_path).mkdir(parents=True, exist_ok=True)

        self.tracer = AgentTracer()

    def save_trace(self):
        with open(self.storage_path / "trace.json", "w") as f:
           json.dump(self.tracer.get_trace(), f, indent=2)

    def generate(self, parameters: RequestParameters, llm_input="", mode="scene"):
        """
        Main entry point for generating scenes

        Args:
            parameters: RequestParameters object with story settings
            llm_input: Dictionary containing plot outline and character info
            mode: Generation mode (default: "scene")
        """
        if mode == "scene":
            self.scene_loop(parameters)
        else:
            raise AttributeError("Mode not supported")




    def scene_loop(self, parameters: RequestParameters):
        print()
        print("Scene Agent: Generating the scenes...")

        # Get the Characters Sheet
        path_char = self.path_appendix / Path(
            os.getenv("STORAGE_CHARACTER") + "/paths.txt")
        with open(path_char, "r", encoding="utf-8") as f:
            character_sheet = f.read()

        # Get The Scene Outline
        path_scene = self.path_appendix / Path(
            os.getenv("STORAGE_PLOT") + os.getenv("STORAGE_PLOT_SCENES_DIR") + "/paths.txt")
        with open(path_scene, "r", encoding="utf-8") as f:
            lines = [c.strip() for c in f.read().splitlines() if c.strip()]

        scene_paths = [line.split("=", 1)[1] for line in character_sheet.splitlines()]

        for line in scene_paths:
            with open(self.path_appendix / Path(line), "r", encoding="utf-8") as f:
                scene = f.read()

            character_links = self.find_characters_needed(parameters, scene, character_sheet)
            links = [c.strip() for c in character_links.splitlines() if c.strip()]

            characters_info = ""

            for link in links:
                with open(self.path_appendix / Path(link), "r", encoding="utf-8") as f:
                    character = f.read()

                characters_info += character + "\n\n"

            self.generate_scene(parameters, scene, characters_info)

            time.sleep(5)




    def generate_scene(self, parameters: RequestParameters, scene_outline, characters):
        """
        Generates vivid, descriptive scenes based on plot and character info

        Args:
            parameters: Story parameters (genre, tone, style, etc.)
            scene_outline: The plain text about scene outline
            characters: The character info about all the characters needed for the scene
        """

        # Load the prompt template from file
        with open(self.engineering_path, "r", encoding="utf-8") as f:
            template = f.read()

        # Convert user parameters to dictionary format
        request_dict = {
            "genre": parameters.genre,
            "tone": parameters.tone,
            "writing_style": parameters.writing_style
        }
        request_str = json.dumps(request_dict, indent=2)

        # Replace placeholder in template with actual user request
        prompt = template.replace("{user_request}", request_str)

        # Add plot outline to the prompt
        prompt = prompt.replace("{plot_outline}", scene_outline)

        # Add character information to the prompt
        prompt = prompt.replace("{characters}", characters)

        # Call the LLM to generate scenes
        start_time = time.time()
        output_chunks = []
        # response = ollama.generate(model=parameters.model_name, prompt=prompt)

        for chunk in ollama.generate(
                model=parameters.model_name,
                prompt=prompt,
                stream=True
        ):
            text = chunk.get("response", "")
            print(text, end="", flush=True)
            output_chunks.append(text)


        # Extract the generated text from response
        # output_text = response.get("response", "").strip()
        output_text = "".join(output_chunks).strip()
        end_time = time.time()
        print(f"Scene generation took {end_time - start_time:.2f} seconds")

        self.tracer.add_step(prompt=prompt, response=output_text)
        self.save_trace()

        # Extract story name from the output for filename
        name_line = next((line for line in output_text.splitlines() if "Scene" in line), None)

        if not name_line:
            # Fallback filename if Story Name not found
            story_name = "generated_scenes"
        else:
            story_name = name_line.strip()

        time.sleep(5)

        # Save the generated scenes
        self.save_output(output_text, dirpath=self.storage_path, filename=f"{story_name}_scenes")





    def find_characters_needed (self, parameters: RequestParameters, scene, characters_sheet):
        """
        Finds all the characters needed for the scene.
        """

        print()
        print("Scene Agent: Finding Characters...")

        prompt_find = """Make a list of Character Links that are participating in the Scene itself (not the past or future events). Do not use any formatting, only plain text. Do not add any commentary. Do not do anything else. The output should start and end with the list of Character Links, Do not say add anything before or after. Do not add any explanation or additional lines.
        All the Character Links should be exactly and literally the ones defined in the Character Sheet. Do NOT create any new Links, do not divide/merge or change the Links in any way.
        Formatting:
        [Path]
        [Path]
        ...
        Example Input:
        \"\"\"
        Scene Outline:
        Scene 1: Introduction
        - A lone seagull, Kael, is born on a windswept cliff overlooking a coastal village. Unlike his siblings, he fixates on the endless sky, practicing flight patterns that carry him farther than any other gull.
        - Kael helps a shipwrecked sailor, earning the man’s gratitude and the nickname "the swift one." The elder gulls mock him, calling him "the dreamer," while his mother warns him that a gull who does not hunt will starve.
        - Kael’s fascination with the sky grows, leading him to explore beyond the flock’s range, drawing the attention of storm spirits.
        
        Approximate Amount of Words for the Scene: 100

        Past Events Summary (You can Ignore this):

        Future Events Summary (You can ignore this as well):
        Kael’s reckless flights draw the storm spirits’ attention, leading to his eventual rejection by the gull flock. Tomas, a young fisherman, begins following Kael’s aerial journeys, mesmerized by his freedom. Kael’s mother dies, and the flock turns against him, forcing him to seek refuge with Tomas. Tomas dreams of flying and realizes Kael is a bridge between earth and sky. During a storm, Tomas must choose whether to release Kael into the storm spirits or keep him grounded, ultimately setting him free. Months later, Tomas finds a single feather, hinting at Kael’s continued existence beyond the village. The gulls return to the cliffs, but Kael is gone, his spirit now part of the wind.        
        \"\"\"
        
        Character Sheet:
        Kael=memory/PlotAgent/plot/characters/Kael.txt
        Kael’s mother=memory/PlotAgent/plot/characters/Kael’s_mother.txt
        The elder gulls=memory/PlotAgent/plot/characters/The_elder_gulls.txt
        The Flock=memory/PlotAgent/plot/characters/The_Flock.txt
        The Sailor=memory/PlotAgent/plot/characters/The_Sailor.txt
        Tomas=memory/PlotAgent/plot/characters/Tomas.txt
        The villagers=memory/PlotAgent/plot/characters/The_villagers.txt
        The Storm Spirits=memory/PlotAgent/plot/characters/The_Storm_Spirits.txt
        Kael=memory/PlotAgent/plot/characters/Kael.txt
        \"\"\"
        Example Output:
        \"\"\"
        memory/PlotAgent/plot/characters/Kael.txt
        memory/PlotAgent/plot/characters/Kael’s_mother.txt
        memory/PlotAgent/plot/characters/The_elder_gulls.txt
        memory/PlotAgent/plot/characters/The_Sailor.txt
        memory/PlotAgent/plot/characters/The_Storm_Spirits.txt
        \"\"\"
        
        Scene Outline:
        {scene}
                
        Character Sheet:
        {characters}
        """

        prompt_find = prompt_find.replace("{scene}", scene)
        prompt_find = prompt_find.replace("{characters}", characters_sheet)

        response = ollama.generate(model=parameters.model_name, prompt=prompt_find)

        output_text = response.get("response", "").strip()
        #print()
        #print(output_text)

        time.sleep(5)

        return output_text



    def save_output(self, output, dirpath, filename):
        """
        Saves the generated scene content to a file

        Args:
            output: The text content to save
            dirpath: Directory where file should be saved
            filename: Name for the output file
        """
        print()
        print("Scene Agent: Saving the file.")

        # Create filename with underscores instead of spaces
        file = f"{filename.replace(' ', '_')}.txt"
        file = file.strip()
        file = re.sub(r'[\\/:*?"<>|]', '', file)  # remove invalid Windows chars
        file = re.sub(r'\s+', '_', file)  # spaces -> underscores
        file = file.rstrip('. ')
        file_path = dirpath / file

        # Write the scene content to file
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(output)

        # Append the file path to paths.txt for tracking
        with open(self.paths_file, "a", encoding="utf-8") as f:
            # Remove the appendix prefix
            if str(file_path).startswith(str(self.path_appendix)):
                original_path = Path(str(file_path)[len(str(self.path_appendix)):])
            else:
                original_path = file_path

            f.write(f"{filename}={original_path}\n")

        time.sleep(5)

        return file_path