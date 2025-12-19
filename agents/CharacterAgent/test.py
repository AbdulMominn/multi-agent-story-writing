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
        genre=["sci-fi"],
        tone=["mysterious"],
        writing_style="professional, but easy to understand",
        main_idea="A stranded engineer on a distant planet"
    )

    idea = """Main Idea: Lyra Kael, a cunning and empathetic alien biologist, has been studying the planet’s ecosystem for years. She is observant, cautious, and morally driven, often putting herself in danger to protect endangered species.  
Role in Story: Ally and occasional rival to Elias Voss. She challenges his pragmatic, logic-driven mindset with ethical considerations and creative problem-solving. She provides critical knowledge about the planet’s flora and fauna, helping the protagonist survive environmental hazards.  
Interactions: Frequently debates with Elias over risk vs. morality, but respects Kael Veyra’s mentorship and often seeks guidance from them. Occasionally teases the protagonist to encourage growth.  
Purpose: To highlight ethical dilemmas, introduce tension through differing approaches to survival, and assist the protagonist in learning to balance logic with empathy.  
"""

    # Generate the character
    print("\nGenerating character...\n")
    agent.generate(params, idea)

if __name__ == "__main__":
    main()