import re
import time

import ollama
import os
import json
from pathlib import Path
from agents.Base import Agent, RequestParameters
from agents.helpers.Tracer import AgentTracer


class EditorAgent(Agent):
    def __init__(self, storage_path=os.getenv("STORAGE_EDITOR"),
                 engineering_path=os.getenv("ENGINEERING_EDITOR"),
                 paths_appendix = ""):
        if storage_path is None:
            storage_path = "memory/EditorAgent/editor"
        if engineering_path is None:
            engineering_path = "memory/EditorAgent/engineering/editor_prompt.txt"


        self.storage_path = Path(paths_appendix + storage_path)
        self.engineering_path = Path(paths_appendix + engineering_path)

        self.path_appendix = paths_appendix

        # keeping track of all the saved files
        self.paths_file = self.storage_path / "paths.txt"

        super().__init__(self.storage_path, self.engineering_path, self.path_appendix)

        # Create storage directory if it doesn't exist
        Path(self.storage_path).mkdir(parents=True, exist_ok=True)

        self.tracer = AgentTracer()

    def save_trace(self):
        with open(self.storage_path / "trace.json", "w") as f:
            json.dump(self.tracer.get_trace(), f, indent=2)


    def generate(self, parameters: RequestParameters, llm_input, mode="edit"):
        """
        Main entry point for editing and refining the story

        Args:
            parameters: RequestParameters object with story settings
            llm_input: Dictionary containing all agent outputs to review
            mode: Generation mode (default: "edit")
        """
        if mode == "edit":
            self.edit_story(parameters, llm_input)
        elif mode == "consistency_check":
            self.check_consistency(parameters, llm_input)
        else:
            raise AttributeError("Mode not supported")

    def edit_story(self, parameters: RequestParameters, llm_input):
        """
        Reviews all story components and produces final polished version

        Checks for:
        - Plot consistency and pacing
        - Character consistency across scenes
        - Scene transitions and flow
        - Grammar and style improvements

        Args:
            parameters: Story parameters (genre, tone, style, etc.)
            llm_input: Dictionary with 'plot', 'characters', and 'scenes'
        """
        print()
        print("Editor Agent: Reviewing and editing the complete story.")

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
        plot_outline = llm_input.get("plot", "")
        prompt = prompt.replace("{plot_outline}", plot_outline)

        # Add character information to the prompt
        characters = llm_input.get("characters", "")
        prompt = prompt.replace("{characters}", characters)

        # Add the scenes to be edited
        scenes = llm_input.get("scenes", "")
        prompt = prompt.replace("{scenes}", scenes)

        # Call the LLM to perform editing and refinement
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

        # Extract the edited story from response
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
            story_name = "final_story"
        else:
            story_name = name_line.replace("Story Name:", "").strip()

        # Save the final edited story
        file_path = self.save_output(output_text, dirpath=self.storage_path, filename=f"{story_name}_final")

        print(f"Editor Agent: Final story saved to {file_path}")
        return file_path

    def check_consistency(self, parameters: RequestParameters, llm_input):
        """
        Performs consistency check without full rewrite
        Returns suggestions for improvements

        Args:
            parameters: Story parameters
            llm_input: Dictionary with all story components
        """
        print()
        print("Editor Agent: Performing consistency check.")

        # This mode provides feedback without rewriting
        # Useful for iterative improvement

        # Load consistency check prompt template
        consistency_template_path = self.engineering_path.parent / "consistency_check_prompt.txt"

        with open(consistency_template_path, "r", encoding="utf-8") as f:
            template = f.read()

        # Build the prompt with all story components
        prompt = template
        prompt = prompt.replace("{plot_outline}", llm_input.get("plot", ""))
        prompt = prompt.replace("{characters}", llm_input.get("characters", ""))
        prompt = prompt.replace("{scenes}", llm_input.get("scenes", ""))

        # Get consistency feedback from LLM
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

        feedback = "".join(output_chunks).strip()
        end_time = time.time()
        print(f"Check Consistency took {end_time - start_time:.2f} seconds")
        self.tracer.add_step(prompt=prompt, response=feedback)
        self.save_trace()

        # Save the consistency report
        self.save_output(feedback, dirpath=self.storage_path, filename="consistency_report")

        return feedback

    def save_output(self, output, dirpath, filename):
        """
        Saves the edited story content to a file

        Args:
            output: The text content to save
            dirpath: Directory where file should be saved
            filename: Name for the output file
        """
        print()
        print("Editor Agent: Saving the file.")

        # Create filename with underscores instead of spaces
        file = f"{filename.replace(' ', '_')}.txt"
        file = file.strip()
        file = re.sub(r'[\\/:*?"<>|]', '', file)  # remove invalid Windows chars
        file = re.sub(r'\s+', '_', file)  # spaces -> underscores
        file = file.rstrip('. ')
        file_path = dirpath / file

        # Write the edited content to file
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(output)

        # Append the file path to paths.txt for tracking
        with open(self.paths_file, "a", encoding="utf-8") as f:
            # Remove the appendix prefix
            if str(file_path).startswith(self.path_appendix):
                original_path = Path(str(file_path)[len(self.path_appendix):])
            else:
                original_path = file_path

            f.write(f"{filename}={original_path}\n")

        return file_path