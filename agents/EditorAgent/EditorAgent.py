import re
import time
import json
import ollama
import os
from pathlib import Path
from agents.Base import Agent, RequestParameters
from agents.helpers.Tracer import AgentTracer


class EditorAgent(Agent):
    def __init__(self, storage_path=os.getenv("STORAGE_EDITOR"),
                 engineering_path=os.getenv("ENGINEERING_EDITOR"),
                 paths_appendix=""):

        if storage_path is None:
            storage_path = "memory/EditorAgent/editor"
        if engineering_path is None:
            engineering_path = "memory/EditorAgent/engineering/editor_prompt.txt"

        self.storage_path = Path(paths_appendix + storage_path)
        self.engineering_path = Path(paths_appendix + engineering_path)
        self.path_appendix = paths_appendix

        self.paths_file = self.storage_path / "paths.txt"

        super().__init__(self.storage_path, self.engineering_path, self.path_appendix)
        Path(self.storage_path).mkdir(parents=True, exist_ok=True)

        self.tracer = AgentTracer()

    def save_trace(self):
        with open(self.storage_path / "trace.json", "w") as f:
            json.dump(self.tracer.get_trace(), f, indent=2)

    # =========================================================
    # CHANGE 1: Editor now retrieves plot, scenes, characters
    #           automatically from filesystem
    # =========================================================
    def _load_plot_outline(self):
        # First, try to load from the plot directory
        plot_dir = self.path_appendix / Path(os.getenv("STORAGE_PLOT") + "/plot")

        # Check for plot files in the plot directory
        plot_files = list(plot_dir.glob("*.txt"))

        # If not found, try looking in the plot/plot subdirectory
        if not plot_files:
            plot_subdir = plot_dir / "plot"
            if plot_subdir.exists():
                plot_files = list(plot_subdir.glob("*.txt"))

        # If still not found, look for paths.txt to find the plot file
        if not plot_files:
            plot_paths_file = plot_dir / "paths.txt"
            if plot_paths_file.exists():
                with open(plot_paths_file, "r", encoding="utf-8") as f:
                    lines = [l.strip() for l in f if l.strip()]
                    for line in lines:
                        if "=" in line:
                            filename, path = line.split("=", 1)
                            plot_path = self.path_appendix / Path(path)
                            if plot_path.exists():
                                with open(plot_path, "r", encoding="utf-8") as pf:
                                    return pf.read()

        # If we found plot files, read the first one
        if plot_files:
            with open(plot_files[0], "r", encoding="utf-8") as f:
                return f.read()

        # If we still don't have a plot, create a placeholder or raise error
        raise FileNotFoundError(f"No plot file found for EditorAgent. Looked in: {plot_dir}")

    # def _load_scenes(self):
    #     scene_paths_file = self.path_appendix / Path(
    #         os.getenv("STORAGE_SCENE") + "/paths.txt"
    #     )
    #
    #     with open(scene_paths_file, "r", encoding="utf-8") as f:
    #         lines = [l.strip() for l in f if l.strip()]
    #
    #     scene_paths = [line.split("=", 1)[1] for line in lines]
    #
    #     scenes = []
    #     for path in scene_paths:
    #         with open(self.path_appendix / Path(path), "r", encoding="utf-8") as sf:
    #             scenes.append(sf.read())
    #
    #     return "\n\n".join(scenes)
    import json
    from pathlib import Path

    def _load_scenes(self):
        # Read from the trace.json file in your SceneAgent/scene directory
        trace_path = self.path_appendix / Path("memory/SceneAgent/scene/trace.json")

        try:
            with open(trace_path, "r", encoding="utf-8") as f:
                trace_data = json.load(f)
        except FileNotFoundError:
            # Fallback: try to find the trace file relative to current directory
            trace_path = Path("memory/SceneAgent/scene/trace.json")
            if not trace_path.exists():
                # Try one more path variation
                trace_path = Path("./memory/SceneAgent/scene/trace.json")

            with open(trace_path, "r", encoding="utf-8") as f:
                trace_data = json.load(f)

        scenes = []

        # Extract scene responses from trace data
        for step in trace_data:
            print(step)
            if "response" in step:
                response = step["response"]

                # Check if this is an actual scene (not commentary/analysis)
                # Based on your trace data, scenes have specific formatting
                if "Story Name:" in response or "Scene " in response or "\nScene " in response:
                    scenes.append(response)
                # Alternatively, you could check step_number to identify scene steps
                elif step.get("step_number") in [1, 2, 3, 4, 5, 6]:  # Your scene steps
                    scenes.append(response)

        # If no scenes were found with the filters, return all responses
        if not scenes:
            scenes = [step["response"] for step in trace_data if "response" in step]

        return "\n\n".join(scenes)


    # =========================================================
    # CHANGE 2: Character compression to reduce token usage
    # =========================================================
    def _compress_character(self, text: str) -> str:
        lines = [l.strip() for l in text.splitlines() if l.strip()]
        summary = []

        for line in lines:
            if any(key in line.lower() for key in [
                "name", "role", "traits", "motivation",
                "dialogue", "fear", "boundary", "arc"
            ]):
                summary.append(line)

        return "\n".join(summary[:8])

    def _load_characters(self):
        char_dir = self.path_appendix / Path(
            os.getenv("STORAGE_CHARACTER") + "/characters"
        )
        char_files = list(char_dir.glob("*.txt"))

        summaries = []
        for file in char_files:
            with open(file, "r", encoding="utf-8") as f:
                summaries.append(self._compress_character(f.read()))

        return "\n\n".join(summaries)

    # =========================================================
    # MAIN ENTRY
    # =========================================================
    def generate(self, parameters: RequestParameters, llm_input="", mode="edit"):
        if mode == "edit":
            return self.edit_story(parameters)
        elif mode == "consistency_check":
            return self.check_consistency(parameters)
        else:
            raise AttributeError("Mode not supported")

    def edit_story(self, parameters: RequestParameters):
        print("\nEditor Agent: Editing final story.")

        with open(self.engineering_path, "r", encoding="utf-8") as f:
            template = f.read()

        request_dict = {
            "genre": parameters.genre,
            "tone": parameters.tone,
            "writing_style": parameters.writing_style,
            "main_idea": parameters.main_idea,
            "target_length": parameters.length
        }

        # =========================================================
        # CHANGE 3: Safe, deterministic prompt assembly
        # =========================================================
        prompt = template
        prompt = prompt.replace("{user_request}", json.dumps(request_dict, indent=2))
        prompt = prompt.replace("{plot_outline}", self._load_plot_outline())
        prompt = prompt.replace("{characters}", self._load_characters())
        prompt = prompt.replace("{scenes}", self._load_scenes())

        start_time = time.time()
        output_chunks = []

        for chunk in ollama.generate(
            model=parameters.model_name,
            prompt=prompt,
            stream=True
        ):
            text = chunk.get("response", "")
            print(text, end="", flush=True)
            output_chunks.append(text)

        output_text = "".join(output_chunks).strip()
        end_time = time.time()
        print(f"\nEditor generation took {end_time - start_time:.2f} seconds")

        self.tracer.add_step(prompt=prompt, response=output_text)
        self.save_trace()

        name_line = next(
            (line for line in output_text.splitlines() if "Story Name:" in line),
            None
        )

        story_name = (
            name_line.replace("Story Name:", "").strip()
            if name_line else "final_story"
        )

        file_path = self.save_output(
            output_text,
            dirpath=self.storage_path,
            filename=f"{story_name}_final"
        )

        print(f"Editor Agent: Final story saved to {file_path}")
        return file_path

    def check_consistency(self, parameters: RequestParameters):
        print("\nEditor Agent: Running consistency check.")

        consistency_prompt_path = self.engineering_path.parent / "consistency_check_prompt.txt"
        with open(consistency_prompt_path, "r", encoding="utf-8") as f:
            template = f.read()

        prompt = template
        prompt = prompt.replace("{plot_outline}", self._load_plot_outline())
        prompt = prompt.replace("{characters}", self._load_characters())
        prompt = prompt.replace("{scenes}", self._load_scenes())

        output_chunks = []
        for chunk in ollama.generate(
            model=parameters.model_name,
            prompt=prompt,
            stream=True
        ):
            text = chunk.get("response", "")
            print(text, end="", flush=True)
            output_chunks.append(text)

        feedback = "".join(output_chunks).strip()
        self.tracer.add_step(prompt=prompt, response=feedback)
        self.save_trace()

        self.save_output(feedback, self.storage_path, "consistency_report")
        return feedback

    def save_output(self, output, dirpath, filename):
        print("\nEditor Agent: Saving output.")

        file = f"{filename.replace(' ', '_')}.txt"
        file = re.sub(r'[\\/:*?"<>|]', '', file)
        file_path = dirpath / file

        with open(file_path, "w", encoding="utf-8") as f:
            f.write(output)

        with open(self.paths_file, "a", encoding="utf-8") as f:
            original_path = (
                Path(str(file_path)[len(self.path_appendix):])
                if str(file_path).startswith(self.path_appendix)
                else file_path
            )
            f.write(f"{filename}={original_path}\n")

        return file_path
