import os
import re
from pathlib import Path
from dotenv import load_dotenv

from agents.Base import RequestParameters
from llm.start_llm import start_ollama_model
from agents.helpers import Cleaner


class StoryOrchestrator:
    def __init__(self, path_appendix=""):
        if path_appendix is None:
            self.path_appendix = ""
        else:
            self.path_appendix = path_appendix

        self.params = RequestParameters(
            genre=[""],
            tone=[""],
            writing_style="",
            main_idea=""
        )

        print()
        print("Initializing Storytelling System...")

        # Path to the .env file
        dotenv_path = Path(__file__).resolve().parents[1] / ".env"
        load_dotenv(dotenv_path)

        from agents.PlotAgent import PlotAgent
        from agents.CharacterAgent import CharacterAgent
        from agents.SceneAgent import SceneAgent
        from agents.EditorAgent import EditorAgent

        # Init AI agents
        self.plotAgent = PlotAgent(path_appendix=self.path_appendix)
        self.characterAgent = CharacterAgent(path_appendix=self.path_appendix)
        self.sceneAgent = SceneAgent(path_appendix=self.path_appendix)
        self.editorAgent = EditorAgent(paths_appendix=self.path_appendix)

        start_ollama_model()

        Cleaner(path_appendix=self.path_appendix).clean()

    def user_prompt(self):
        print()
        print("Getting Input")

        genre = input("Genre: ").strip()
        tone = input("Tone: ").strip()
        writing_style = input("Writing style: ").strip()
        main_idea = input("Main idea: ").strip()

        self.params = RequestParameters(
            genre=[genre],
            tone=[tone],
            writing_style=writing_style,
            main_idea=main_idea
        )

    def run(self):
        self.user_prompt()

        print()
        print("Starting AI Agents...")

        # Plot
        self.plotAgent.generate(self.params, mode="plot")
        self.plotAgent.generate(self.params, mode="summarize_scenes")

        # Characters
        self.characterAgent.generate(self.params)

        # Scenes
        self.sceneAgent.generate(self.params)

        # Editor
        self.editorAgent.generate(self.params, mode="edit")

        #Save
        self.combine_files()

        print()
        print("The Story is Ready! Enjoy!")

    def combine_files(self):
        print()
        print("Combining Final Story...")

        paths_file = Path(self.path_appendix + os.getenv("STORAGE_EDITOR") + "paths.txt")

        with open(paths_file, "r", encoding="utf-8") as f:
            scenes = [c.strip() for c in f.read().strip().splitlines() if c.strip()]

        name_line = ""
        scenes_combined = []
        for link in scenes:
            with open(Path(self.path_appendix + link), "r", encoding="utf-8") as f:
                scene = f.read().strip()

            name_line = next((line for line in scene.splitlines() if "Story Name:" in line), None)

            scene = "\n".join(
                line for line in scene.splitlines()
                if "Story Name:" not in line
            ).strip()

            scenes_combined.append(scene)

        self.save_output(scenes_combined, Path(self.path_appendix + os.getenv("FINAL")), name_line)

    def save_output(self, output, dirpath, filename):
        print()

        print("Saving the final file... ")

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

        return file_path
