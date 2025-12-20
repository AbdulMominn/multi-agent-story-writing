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

        # Set up storage path for saving scene outputs
        self.storage_path = Path(path_appendix + storage_path)
        self.engineering_path = Path(path_appendix + engineering_path)

        # File to keep track of all saved scene paths
        self.paths_file = self.storage_path / "paths.txt"

        # Initialize parent Agent class
        super().__init__(self.storage_path, self.engineering_path)
        # Create storage directory if it doesn't exist
        Path(self.storage_path).mkdir(parents=True, exist_ok=True)

        self.tracer = AgentTracer()

    def save_trace(self):
        with open(self.storage_path / "trace.json", "w") as f:
           json.dump(self.tracer.get_trace(), f, indent=2)

    def generate(self, parameters: RequestParameters, llm_input, mode="scene"):
        """
        Main entry point for generating scenes

        Args:
            parameters: RequestParameters object with story settings
            llm_input: Dictionary containing plot outline and character info
            mode: Generation mode (default: "scene")
        """
        if mode == "scene":
            self.generate_scene(parameters, llm_input)
        else:
            raise AttributeError("Mode not supported")

    def generate_scene(self, parameters: RequestParameters, llm_input):
        """
        Generates vivid, descriptive scenes based on plot and character info

        Args:
            parameters: Story parameters (genre, tone, style, etc.)
            llm_input: Dictionary with 'plot_outline' and 'characters' data
        """
        print()
        print("Scene Agent: Generating the scenes.")

        # Load the prompt template from file
        with open(self.engineering_path, "r", encoding="utf-8") as f:
            template = f.read()

        # Convert user parameters to dictionary format
        request_dict = {
            "genre": parameters.genre,
            "tone": parameters.tone,
            "writing_style": parameters.writing_style,
            "main_idea": parameters.main_idea,
            "target_length": parameters.length
        }
        request_str = json.dumps(request_dict, indent=2)

        # Replace placeholder in template with actual user request
        prompt = template.replace("{user_request}", request_str)

        # Add plot outline to the prompt
        plot_outline = llm_input.get("plot_outline", "")
        prompt = prompt.replace("{plot_outline}", plot_outline)

        # Add character information to the prompt
        characters = llm_input.get("characters", "")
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
        name_line = next((line for line in output_text.splitlines() if "Story Name:" in line), None)

        if not name_line:
            # Fallback filename if Story Name not found
            story_name = "generated_scenes"
        else:
            story_name = name_line.replace("Story Name:", "").strip()

        # Save the generated scenes
        self.save_output(output_text, dirpath=self.storage_path, filename=f"{story_name}_scenes")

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
        file_path = dirpath / file

        # Write the scene content to file
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(output)

        # Append the file path to paths.txt for tracking
        with open(self.paths_file, "a", encoding="utf-8") as f:
            # Remove the appendix prefix
            if str(file_path).startswith(self.path_appendix):
                original_path = Path(str(file_path)[len(self.path_appendix):])

            f.write(f"{filename}={original_path}\n")

        return file_path