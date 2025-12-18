import ollama
import os
import json
from pathlib import Path
from agents.Base import Agent, RequestParameters


class PlotAgent(Agent):
    def __init__(self, storage_path=os.getenv("STORAGE_PLOT"),
                 engineering_path=os.getenv("ENGINEERING_PLOT_DIR"),
                 path_appendix="../.."):
        self.storage_path = Path(path_appendix + "/" + storage_path)
        self.engineering_path = Path(path_appendix + "/" + engineering_path)

        super().__init__(self.storage_path, self.engineering_path)
        Path(self.storage_path).mkdir(parents=True, exist_ok=True)




    def generate(self, parameters: RequestParameters, llm_input = "", mode = "plot"):
        """
        Executes the method for generating requested info
        mode: plot |
        """

        if mode == "plot":
            self.generate_plot(parameters)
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
            f.write(f"{filename}={file_path}\n")

        return file_path
