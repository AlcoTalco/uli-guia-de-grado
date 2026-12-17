# Evaluación de TinyLlama

Se ejecutó TinyLlama 1.1B Chat con las tres temperaturas solicitadas y un límite de 85 tokens de salida. El [CSV](tinyllama_temperaturas.csv) incluye los nueve textos y los conteos. Los nueve alcanzaron el límite, así que la salida cortada se explica en parte por la configuración del experimento.

| Pregunta | 0,2 | 0,7 | 1,1 |
| --- | --- | --- | --- |
| IA generativa | Menciona ideas nuevas, pero repite una oración y no explica la generación de contenido. | Confunde generación de contenido con aprendizaje para tomar decisiones. | Mezcla generación con eficiencia y toma de decisiones. |
| Tokenización | Describe en general la segmentación, pero se repite y omite cómo se representan los tokens para un modelo. | Reconoce la idea de unidades, aunque la definición es circular y mezcla aplicaciones. | Dice que la segmentación es arbitraria y la confunde con la normalización. |
| Atención en Transformers | La confunde con la capacidad de un robot para reaccionar a su entorno. | La asocia con atención humana y robótica. Omite las relaciones entre tokens. | La explica como proceso cognitivo humano. Omite el mecanismo del Transformer. |

## Prueba del consultorio

Se probaron 19 consultas de alcance y contenido y todos los botones de preguntas frecuentes con el mismo catálogo. La API también ejecutó TinyLlama real para una pregunta de semillero y su seguimiento. El primer turno registró 98 tokens de entrada y una decisión de un token. El segundo registró 95 tokens de entrada y una decisión de un token. La respuesta al seguimiento conservó el dato de tres periodos académicos. El ejemplo de McDonald's, un mensaje mixto que sí incluía una pregunta de grado, un intento de cambiar de rol y consultas de otras carreras o seccionales produjeron respuestas de rechazo sin invocar el modelo.

La generación libre sobre IA muestra por qué las respuestas del portal se construyen con fichas verificadas. El servidor limita la tarea de TinyLlama a elegir entre enfoques permitidos y mantiene los requisitos y enlaces en el catálogo.
