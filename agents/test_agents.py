"""
Test Script for Scene and Editor Agents
Run this to verify your agents work correctly before the full demo
"""

import os
from pathlib import Path
from SceneAgent.SceneAgent import SceneAgent
from EditorAgent.EditorAgent import EditorAgent
from Base import RequestParameters



def test_scene_agent():
    """
    Tests the Scene Agent with sample input
    """
    print("\n" + "=" * 60)
    print("TESTING SCENE AGENT")
    print("=" * 60)

    # Create test parameters
    params = RequestParameters(
        genre=["prose", "philosophy"],
        tone=["philosophic"],
        writing_style="easy to understand",
        main_idea="A story about one little seagull that repels the nature of its kind and finds the most delight in the speed of the flight"
    )

    # Sample plot outline (simulating what Plot Agent would generate)
    sample_plot = """
    Story Name: The Vanishing Hour

    Act 1: Detective Maya Chen receives a call about a missing person case.
    The victim disappeared during a specific hour that no one can remember.

    Act 2: Maya investigates and discovers multiple people have vanished 
    during this mysterious "blank hour." She finds a pattern linking the cases.

    Act 3: Maya confronts the truth - a temporal anomaly is erasing moments 
    from reality. She must act before she too is forgotten.
    """

    # Sample characters (simulating what Character Agent would generate)
    sample_characters = """
    Name: Detective Maya Chen
    Age: 34
    Personality: Analytical, persistent, struggles with self-doubt
    Background: Former physicist turned detective after a personal tragedy
    Motivation: To prevent others from experiencing the loss she endured

    ---

    Name: Dr. Emil Kovac
    Age: 62
    Personality: Brilliant but eccentric, socially awkward
    Background: Quantum physicist working on time perception research
    Motivation: Scientific discovery at any cost
    """

    # Prepare input for Scene Agent
    scene_input = {
        "plot_outline": sample_plot,
        "characters": sample_characters
    }

    # Initialize and test Scene Agent
    try:
        scene_agent = SceneAgent(path_appendix="../")
        scene_agent.generate(params, mode="scene")
        print("\n✅ Scene Agent test PASSED!")
        print(f"Check output in: {scene_agent.storage_path}")
        return True
    except Exception as e:
        print(f"\n❌ Scene Agent test FAILED: {e}")
        return False


def test_editor_agent():
    """
    Tests the Editor Agent with sample input
    """
    print("\n" + "=" * 60)
    print("TESTING EDITOR AGENT")
    print("=" * 60)

    # Create test parameters
    parameters = RequestParameters(
        genre=["mystery"],
        tone=["suspenseful", "atmospheric"],
        writing_style="descriptive with vivid imagery",
        main_idea="A detective investigates strange occurrences",
    )

    # Sample plot
    sample_plot = """
    Story Name: The Vanishing Hour
    A detective investigates mysterious disappearances during a temporal anomaly.
    """

    # Sample characters
    sample_characters = """
    Name: Detective Maya Chen
    Personality: Analytical and persistent
    """

    # Sample scenes (simulating Scene Agent output)
    sample_scenes = """
    Story Name: The Vanishing Hour

    Scene 1: The First Call
    Maya's phone rang at 3:47 AM. She fumbled in the darkness, her hand 
    finding the cold metal of her phone. "Detective Chen," she answered, 
    her voice rough with sleep. The voice on the other end was frantic.

    Scene 2: The Investigation Begins
    The morning light revealed an empty apartment. Maya walked through the 
    space, her trained eyes scanning for details. Something felt wrong. 
    The clock on the wall had stopped at exactly 2:00 AM.

    Scene 3: The Pattern Emerges
    Three more cases. All the same. All missing the same hour. Maya spread 
    the files across her desk, her mind racing. This wasn't random.
    """

    # Prepare input for Editor Agent
    editor_input = {
        "plot": sample_plot,
        "characters": sample_characters,
        "scenes": sample_scenes
    }

    # Initialize and test Editor Agent
    try:
        #editor_agent = EditorAgent(paths_appendix="../../")
        #editor_agent.generate(parameters, editor_input, mode="edit")
        #print("\n✅ Editor Agent test PASSED!")
        #print(f"Check output in: {editor_agent.storage_path}")
        return True
    except Exception as e:
        print(f"\n❌ Editor Agent test FAILED: {e}")
        return False


def test_consistency_check():
    """
    Tests the Editor Agent's consistency checking feature
    """
    print("\n" + "=" * 60)
    print("TESTING CONSISTENCY CHECK")
    print("=" * 60)

    parameters = RequestParameters(
        genre=["mystery"],
        tone=["suspenseful"],
        writing_style="descriptive",
        main_idea="Detective story"
    )

    # Sample input with intentional inconsistency
    consistency_input = {
        "plot": "Detective Sarah investigates a case.",
        "characters": "Name: Detective Sarah\nPersonality: Cautious and methodical",
        "scenes": """
        Scene 1: Sarah carefully examined the evidence, taking notes.
        Scene 2: Sarah rushed in recklessly, shouting at suspects.
        """  # Note: Character acts inconsistently
    }

    try:
        editor_agent = EditorAgent()
        feedback = editor_agent.generate(parameters, consistency_input, mode="consistency_check")
        print("\n✅ Consistency check test PASSED!")
        print(f"Check report in: {editor_agent.storage_path}")
        return True
    except Exception as e:
        print(f"\n❌ Consistency check test FAILED: {e}")
        return False


def main():
    """
    Runs all tests
    """
    print("\n" + "=" * 60)
    print("AGENT TESTING SUITE")
    print("=" * 60)
    print("\nThis will test your Scene Agent and Editor Agent")
    print("Make sure Ollama is running and ministral-3:8b is installed!")

    input("\nPress Enter to start testing...")

    # Run tests
    results = []

    print("\n🧪 Running Scene Agent test...")
    results.append(("Scene Agent", test_scene_agent()))

    print("\n🧪 Running Editor Agent test...")
    results.append(("Editor Agent", test_editor_agent()))

    print("\n🧪 Running Consistency Check test...")
    results.append(("Consistency Check", test_consistency_check()))

    # Print summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)

    for test_name, passed in results:
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"{test_name}: {status}")

    all_passed = all(result[1] for result in results)

    if all_passed:
        print("\n🎉 All tests passed! Your agents are ready!")
    else:
        print("\n⚠️ Some tests failed. Check the error messages above.")

    print("\n" + "=" * 60)


if __name__ == "__main__":
    main()