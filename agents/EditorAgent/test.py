# def main():
#     import os
#     from pathlib import Path
#     from dotenv import load_dotenv
#
#     # Path to your .env file
#     dotenv_path = Path(__file__).resolve().parents[2] / ".env"
#     load_dotenv(dotenv_path)
#
#     # Add project root to sys.path if needed
#     import sys
#     sys.path.append(str(Path('.').resolve()))
#
#     from EditorAgent import EditorAgent
#     from agents.Base import RequestParameters
#
#     # Create the agent
#     agent = EditorAgent(path_appendix="../../")
#
#     print("\n" + "=" * 80)
#     print("DEBUGGING EDITOR AGENT - CHECKING INPUT FILES")
#     print("=" * 80 + "\n")
#
#     # Check what files exist
#     path_appendix = Path("../../")
#
#     # Check plot
#     plot_dir = path_appendix / Path(os.getenv("STORAGE_PLOT") + os.getenv("STORAGE_PLOT_PLOT_DIR"))
#     print(f"Plot directory: {plot_dir}")
#     print(f"Plot exists: {plot_dir.exists()}")
#     if (plot_dir / "paths.txt").exists():
#         with open(plot_dir / "paths.txt", "r") as f:
#             print(f"Plot paths.txt content:\n{f.read()}\n")
#
#     # Check characters
#     char_dir = path_appendix / Path(os.getenv("STORAGE_PLOT") + os.getenv("STORAGE_PLOT_CHARACTERS_DIR"))
#     print(f"Characters directory: {char_dir}")
#     print(f"Characters exists: {char_dir.exists()}")
#     if (char_dir / "paths.txt").exists():
#         with open(char_dir / "paths.txt", "r") as f:
#             content = f.read()
#             print(f"Characters paths.txt content:\n{content}")
#             print(f"Number of character files: {len([l for l in content.splitlines() if l.strip()])}\n")
#
#     # Check scenes
#     scene_dir = path_appendix / Path(os.getenv("STORAGE_SCENE"))
#     print(f"Scene directory: {scene_dir}")
#     print(f"Scene exists: {scene_dir.exists()}")
#     if (scene_dir / "paths.txt").exists():
#         with open(scene_dir / "paths.txt", "r") as f:
#             content = f.read()
#             print(f"Scene paths.txt content:\n{content}")
#             print(f"Number of scene files: {len([l for l in content.splitlines() if l.strip()])}\n")
#
#     # Read and display one scene to check content
#     if (scene_dir / "paths.txt").exists():
#         with open(scene_dir / "paths.txt", "r") as f:
#             lines = [l.strip() for l in f.read().splitlines() if l.strip()]
#
#         if lines:
#             first_scene_path = lines[0].split("=", 1)[1]
#             print(f"\n{'=' * 80}")
#             print(f"FIRST SCENE FILE CONTENT ({first_scene_path}):")
#             print('=' * 80)
#             with open(path_appendix / Path(first_scene_path), "r", encoding="utf-8") as f:
#                 scene_content = f.read()
#                 print(f"Length: {len(scene_content)} characters")
#                 print(f"Word count: ~{len(scene_content.split())} words")
#                 print(f"\nFirst 500 characters:\n{scene_content[:500]}...\n")
#
#     print("\n" + "=" * 80)
#     print("RUNNING EDITOR AGENT")
#     print("=" * 80 + "\n")
#
#     # Define the story parameters
#     params = RequestParameters(
#         genre=["horror", "Thriller"],
#         tone=["unsettling"],
#         writing_style="easy to understand",
#         main_idea="A story about 6 friends who went to find out if the skin freak was real or not which lead them to their death and only one survives in the end"
#     )
#
#     # Run editor
#     agent.generate(params, mode="edit")
#
#     print("\n" + "=" * 80)
#     print("CHECKING EDITOR OUTPUT")
#     print("=" * 80 + "\n")
#
#     # Check what was generated
#     editor_dir = path_appendix / Path(os.getenv("STORAGE_EDITOR"))
#     if (editor_dir / "paths.txt").exists():
#         with open(editor_dir / "paths.txt", "r") as f:
#             content = f.read()
#             print(f"Editor output paths.txt:\n{content}\n")
#
#             lines = [l.strip() for l in content.splitlines() if l.strip()]
#             if lines:
#                 output_path = lines[-1].split("=", 1)[1]  # Get last generated file
#                 with open(path_appendix / Path(output_path), "r", encoding="utf-8") as f:
#                     final_story = f.read()
#                     print(f"Final story length: {len(final_story)} characters")
#                     print(f"Final story word count: ~{len(final_story.split())} words")
#                     print(f"\nStory starts with:\n{final_story[:300]}...")
#
#
# if __name__ == "__main__":
#     main()

def main():
    import os
    from pathlib import Path
    from dotenv import load_dotenv  # pip install python-dotenv

    # Path to your .env file
    dotenv_path = Path(__file__).resolve().parents[2] / ".env"
    load_dotenv(dotenv_path)

    print("STORAGE_EDITOR:", os.getenv("STORAGE_EDITOR"))
    print("ENGINEERING_EDITOR:", os.getenv("ENGINEERING_EDITOR"))

    # Add project root to sys.path if needed
    import sys
    sys.path.append(str(Path('.').resolve()))

    # Import your agent and request parameters
    from agents.EditorAgent import EditorAgent
    from agents.Base import RequestParameters
    from llm.start_llm import  start_ollama_model
    from agents.helpers import Cleaner

    start_ollama_model()

    # Create the agent
    agent = EditorAgent(paths_appendix="../../")  # uses .env values automatically

#    Cleaner().clean()

    # Define the story/character parameters
    params = RequestParameters(
        genre=["horror", "Thriller"],
        tone=["unsettling"],
        writing_style="easy to understand",
        main_idea="A story about 6 friends who went to find out if the skin freak was real or not which lead them to their death and only one survives in the end"
    )

    # Generate the character
    print("\nGenerating character...\n")
    agent.generate(params , mode="edit")

if __name__ == "__main__":
    main()