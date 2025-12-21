def main():
    from StoryOchestrator import StoryOrchestrator

    from pathlib import Path
    from dotenv import load_dotenv

    # Path to your .env file
    dotenv_path = Path(__file__).resolve().parents[0] / ".env"
    load_dotenv(dotenv_path)

    story_orchestrator = StoryOrchestrator(path_appendix="")

    story_orchestrator.run()

if __name__ == "__main__":
    main()