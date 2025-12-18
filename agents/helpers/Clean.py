from pathlib import Path
import os
from dotenv import load_dotenv

class Cleaner:
    def __init__(self, path_appendix="../.."):

        # Path to your .env file
        dotenv_path = Path(__file__).resolve().parents[2] / ".env"
        load_dotenv(dotenv_path)

        self.paths_file = "paths.txt"

        self.directories = []
        # add all the folders that need to be cleaned here
        self.directories.append(Path(path_appendix + "/" + os.getenv("STORAGE_CHARACTER")))
        self.directories.append(Path(path_appendix + "/" + os.getenv("STORAGE_PLOT") + "/" + os.getenv("STORAGE_PLOT_PLOT_DIR")))
        self.directories.append(
            Path(path_appendix + "/" + os.getenv("STORAGE_PLOT") + "/" + os.getenv("STORAGE_PLOT_SCENES_DIR")))
        self.directories.append(
            Path(path_appendix + "/" + os.getenv("STORAGE_PLOT") + "/" + os.getenv("STORAGE_PLOT_CHARACTERS_DIR")))
        self.directories.append(
            Path(path_appendix + "/" + os.getenv("STORAGE_PLOT") + "/" + os.getenv("STORAGE_PLOT_SETUP_INFO_DIR")))


    def clean(self):
        print("Cleaning up the directories...")

        for directory in self.directories:

            # Delete all files in the folder except paths.txt
            for file in directory.iterdir():
                if file.is_file():
                    if file.name != "paths.txt":
                        file.unlink()

                    elif file.name == self.paths_file:
                        with open(file, "w", encoding="utf-8") as f:
                            pass