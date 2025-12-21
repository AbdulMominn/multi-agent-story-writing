Use the Base.py as the base for the Agent classes

Uses ollama's ministral-3:8b model

# Simple AI Storytelling System

Generate the story with the 4-agent System.

---

## Authors

### Liudmyla Zhukova (liudmyla.zhukova@student.kdg.be)
### Abdul Momin (abdulmomin.momin@student.kdg.be)

---

## Description

As a user you can input the desired `Genre`, `Tone`, `Writing Style`, and `Main Idea`. The System will then generate the `Plot outline`, `Character Sheets`, `Scenes`, and finally combine it all into the `Story`.

---

## Getting Started

Make sure to:
- Have `Ollama` installed on your machine;
- Have `python 3.10` or higher;
- Install all the dependencies from `requirements.txt` using command `pip install -r requirements.txt` in the root folder of the project;
- Make sure your machine can run ollama's `ministral-3:8b` model

---

## Acknowledgments

* ChatGPT <3

---

## The initial plan of the System (It changed)
https://docs.google.com/document/d/1LZROiWqrdolTouDdiueTyE8DrEHh5C0dOaD5z9ivmOw/edit?usp=sharing

---

## The Project Description

### Plot Agent

- Generates `Plot Outline` based on the user input (`Genre`, `Tone`, `Writing Style`, and `Main Idea`).
- `Finds and Summarizes the Characters` for the `Character Agent` to make more detailed characters.
- `Summarizes the Past&Future` events for every Scene for the `Scene Agent` to make better scenes.

### Character Agent

- Creates the `Character Sheets` based on the `Plot Outline` and `Charcater Summary`.

### Scene Agent

- Generates the `Scenes` one by one using the `Character Sheets` and `Scene Summary`.

### Editor Agent

- 