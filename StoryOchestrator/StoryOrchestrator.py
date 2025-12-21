from pathlib import Path
from dotenv import load_dotenv

from agents.Base import RequestParameters
from llm.start_llm import  start_ollama_model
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
        self.plotAgent.generate(self.params, mode="get_characters")
        self.plotAgent.generate(self.params, mode="summarize_scenes")

        # Characters
        self.characterAgent.generate(self.params)

        # Scenes
        self.sceneAgent.generate(self.params)

        # Editor
        #self.editorAgent.generate(self.params)

        print()
        print("The Story is Ready! Enjoy!")