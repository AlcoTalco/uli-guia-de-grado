import csv
from pathlib import Path

from tinyllama import experiment

QUESTIONS = [
    "¿Qué es la inteligencia artificial generativa?",
    "¿Qué es la tokenización en un modelo de lenguaje?",
    "¿Qué es la atención en un Transformer?",
]


if __name__ == "__main__":
    output = Path(__file__).with_name("tinyllama_temperaturas.csv")
    with output.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file, delimiter=";")
        writer.writerow(("Pregunta", "Temperatura", "Tokens entrada", "Tokens salida", "Respuesta", "Observación"))
        writer.writerows(experiment(QUESTIONS, [0.2, 0.7, 1.1]))
    print(output)
