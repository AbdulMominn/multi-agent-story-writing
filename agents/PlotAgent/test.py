def main():
    import os
    from pathlib import Path
    from dotenv import load_dotenv  # pip install python-dotenv

    # Path to your .env file
    dotenv_path = Path(__file__).resolve().parents[2] / ".env"
    load_dotenv(dotenv_path)

    # Add project root to sys.path if needed
    import sys
    sys.path.append(str(Path('.').resolve()))

    # Import your agent and request parameters
    from agents.PlotAgent import PlotAgent
    from agents.Base import RequestParameters
    from llm.start_llm import  start_ollama_model
    from agents.helpers import Cleaner

    start_ollama_model()

    # Create the agent
    agent = PlotAgent(path_appendix="../../") # uses .env values automatically

#    Cleaner().clean()

    # Define the story/character parameters
    params = RequestParameters(
        genre=["prose", "philosophy"],
        tone=["philosophic"],
        writing_style="easy to understand",
        main_idea="A story about one little seagull that repels the nature of its kind and finds the most delight in the speed of the flight"
    )

    story = """Story Name: The Hollow Choir

Story outline:
1. Introduction:
- Detective Mara Vey arrives in the quiet university town of Eldermere after a routine case goes cold. The town is shrouded in an unnatural stillness, its students and professors moving like ghosts through empty lecture halls.
- Her first case: a graduate student, Elias Voss, is found dead in his dorm room, his throat slit, but no weapon or signs of struggle. The only clue is a single sheet of paper with a musical notation scribbled in red ink—an incomplete melody.
- Mara interviews Elias’s roommate, Lira Kael, a reclusive music theory prodigy. Lira is visibly shaken but insists Elias was obsessed with an old, abandoned concert hall on the outskirts of town, the Eldermere Conservatory, which burned down decades ago.
- The town’s historian, Dr. Hargrove, reveals the conservatory’s fire wasn’t an accident—it was tied to a student orchestra that vanished overnight, their final performance never heard. The town has buried the truth ever since.
2. The Conservatory’s Secret:
- Mara and Lira sneak into the conservatory’s ruins, where they find a hidden chamber beneath the stage. The walls are lined with faded portraits of the vanished orchestra members, their eyes following them.
- A ledger in the chamber details the orchestra’s final rehearsal: they were playing a composition by a long-dead composer, Silas Crowe, whose music was said to "unlock something in the listeners." The night of the performance, the students began hearing whispers in the music, then vanished one by one.
- Lira recognizes the red notation from Elias’s note—it’s a fragment of Crowe’s unfinished symphony, smuggled out of the conservatory years ago. She fears Elias was trying to finish it, believing it held the key to something beyond music.
3. The Whispers Return:
- Elias’s body is exhumed (he was buried in a hurry) and Mara finds a second note in his pocket—a date circled in red: the anniversary of the conservatory fire. The town’s police chief, a former student who was there that night, clams up when asked about it.
- Lira confesses she’s been hearing the music in her dreams—a slow, descending melody that isn’t from any known composer. She wakes with her hands stained red, as if she’s been writing in blood.
- Mara tracks down the chief’s daughter, a student who was present the night of the fire. She reveals her father was part of the orchestra and saw the last member, a violinist named Daniel, vanish mid-performance. The music stopped abruptly, but Daniel’s bow was still in his hand, as if he’d been pulled into it.
4. The Truth in the Music:
- Mara and Lira return to the conservatory ruins, where they find Elias’s body—he didn’t die from the initial attack. His throat was slit *after* death, and his fingers are curled around a shard of glass, still holding the red notation.
- They discover the ledger’s final entry: the symphony wasn’t meant to be played. It was a trap, a way to "call" something that lived in the spaces between notes. The orchestra’s disappearance wasn’t an accident—it was a sacrifice to keep the thing silent.
- Lira’s dreams grow worse: she sees Daniel’s ghost, his eyes hollow, playing the violin in an empty hall. He warns her the music is "singing back," and it’s not just in her head anymore.
5. The Final Performance:
- Mara realizes the red stains on Lira’s hands aren’t ink—they’re dried blood, matching the victims’ wounds. The music isn’t just heard; it’s *felt*, and it’s rewriting reality.
- They find the chief in his office, his face gaunt, his hands trembling as he plays a piano in the corner. He’s been hearing the music too, and he’s been trying to "fix" it by recreating the symphony. The town’s silence isn’t normal—it’s the music’s influence, muting sound to keep the thing from spreading.
- Lira confesses she’s been adding her own notes to the symphony, trying to break the pattern. But the more she plays, the more the thing *responds*, twisting the notes into something that isn’t music anymore.
6. The Choice:
- Mara and Lira storm the conservatory, where the chief is performing the symphony on a restored piano, his voice joining the music in a chorus of whispers. The air hums with an unnatural frequency, and the portraits on the walls begin to move.
- The thing isn’t a ghost—it’s a resonance, a pocket of something that feeds on sound and memory. It’s been dormant for decades, but the symphony is its wake-up call. To stop it, they must destroy the original score, hidden in the ledger, before the final note is played.
- Lira must choose: finish the symphony (freeing the thing but dooming the town to its influence) or burn the ledger (losing the only record of the orchestra’s fate but sealing the thing away forever).
7. The Cost:
- Mara distracts the chief while Lira smashes the ledger. The music cuts off mid-note, and the conservatory trembles as the resonance collapses inward. The chief’s body is found the next morning—his throat slit, his hands still clutching a piece of the ledger.
- The town’s silence lifts, but the students who heard the music before are different now. Some remember fragments of the symphony in their dreams. Lira is one of them, but she’s changed—she sees the music as a language, a way to communicate with something beyond.
- Mara leaves Eldermere, but not before finding a single sheet of paper in her bag—a new red notation, the first note of the symphony, as if the thing is still watching.
"""

    # Generate the character
    print("\nGenerating plot...\n")
    agent.generate(parameters=params, mode="get_characters", llm_input=story)

if __name__ == "__main__":
    main()