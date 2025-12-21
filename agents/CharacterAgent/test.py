def main():
    import os
    from pathlib import Path
    from dotenv import load_dotenv  # pip install python-dotenv

    # Path to your .env file
    dotenv_path = Path(__file__).resolve().parents[2] / ".env"
    load_dotenv(dotenv_path)

    print("STORAGE_CHARACTER:", os.getenv("STORAGE_CHARACTER"))
    print("ENGINEERING_CHARACTER:", os.getenv("ENGINEERING_CHARACTER"))

    # Add project root to sys.path if needed
    import sys
    sys.path.append(str(Path('.').resolve()))

    # Import your agent and request parameters
    from agents.CharacterAgent import CharacterAgent
    from agents.Base import RequestParameters
    from llm.start_llm import  start_ollama_model
    from agents.helpers import Cleaner

    start_ollama_model()

    # Create the agent
    agent = CharacterAgent(path_appendix="../../")  # uses .env values automatically

#    Cleaner().clean()

    # Define the story/character parameters
    params = RequestParameters(
        genre=["prose", "philosophy"],
        tone=["philosophic"],
        writing_style="easy to understand",
        main_idea="A story about one little seagull that repels the nature of its kind and finds the most delight in the speed of the flight"
    )

    # Generate the character
    print("\nGenerating character...\n")
    agent.generate(params)

if __name__ == "__main__":
    main()