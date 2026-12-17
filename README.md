<a name="readme-top"></a>

<div align="center">

[![Contribuidores](https://img.shields.io/github/contributors/AlcoTalco/uli-guia-de-grado?style=for-the-badge&color=2980b9)](https://github.com/AlcoTalco/uli-guia-de-grado/graphs/contributors)
[![Forks](https://img.shields.io/github/forks/AlcoTalco/uli-guia-de-grado?style=for-the-badge&color=64748b)](https://github.com/AlcoTalco/uli-guia-de-grado/forks)
[![Estrellas](https://img.shields.io/github/stars/AlcoTalco/uli-guia-de-grado?style=for-the-badge&color=eab308)](https://github.com/AlcoTalco/uli-guia-de-grado/stargazers)
[![Issues](https://img.shields.io/github/issues/AlcoTalco/uli-guia-de-grado?style=for-the-badge&color=64748b)](https://github.com/AlcoTalco/uli-guia-de-grado/issues)

# Uli · Guía de grado

Explorando lo que puede conseguir un modelo pequeño de lenguaje con una arquitectura bien definida.

[Reportar error](https://github.com/AlcoTalco/uli-guia-de-grado/issues) · [Sugerir algo](https://github.com/AlcoTalco/uli-guia-de-grado/issues)

</div>

<details>
<summary>Tabla de contenidos</summary>

- [¿Por qué nació?](#por-qué-nació)
- [Características principales](#características-principales)
  - [Capturas de pantalla](#capturas-de-pantalla)
- [Arquitectura](#arquitectura)
- [Para empezar](#para-empezar)
  - [Prerequisitos](#prerequisitos)
  - [Instalación](#instalación)
- [Contribuir al proyecto](#contribuir-al-proyecto)
- [Stack tecnológico](#stack-tecnológico)

</details>

## ¿Por qué nació?

¿Qué podemos lograr con un modelo de lenguaje pequeño si le damos una buena arquitectura y una tarea bien definida?

Para mi proyecto final de inteligencia artificial construí Uli, un chatbot universitario que utiliza TinyLlama, un modelo de 1.100 millones de parámetros ejecutado localmente en mi computador. La idea era explorar cuánto puede aportar una arquitectura cuidadosa cuando la potencia de cómputo y las capacidades del modelo son limitadas.

## Características principales

- **Modelo local** — TinyLlama 1.1B Chat realiza inferencia sin un servicio remoto de IA una vez descargado el modelo.
- **Tarea acotada** — El servidor valida preguntas y el modelo elige entre enfoques permitidos.
- **Información respaldada** — La interfaz muestra requisitos y enlaces a partir de fichas de opciones de grado, con alcance de Ingeniería de Sistemas en Cali.
- **Evaluación** — Registré generación libre con distintas temperaturas y pruebas de consultas admitidas y rechazadas. Las salidas libres alcanzaron el límite de 85 tokens; el experimento tiene esa limitación.

### Capturas de pantalla

![Pantalla inicial de Uli ejecutándose localmente](https://github.com/user-attachments/assets/410e33b0-aadc-416b-bab8-c96ed8ce9e42)

*Pantalla inicial del laboratorio original.*

![Consulta real de opciones de grado para Ingeniería de Sistemas](https://github.com/user-attachments/assets/f7568eb4-3e98-43ca-9ebc-42a34a04546e)

*Respuesta del chatbot con modalidades y fuentes consultables.*

La interfaz web se ejecuta localmente. El repositorio incluye las plantillas y los estilos originales para reproducirla.

**Validación del laboratorio original (v4):** ejecuté la aplicación local con TinyLlama 1.1B, PyTorch con soporte CUDA y el servidor Flask. Las consultas de prueba sobre opciones de grado y requisitos de diplomado para Ingeniería de Sistemas devolvieron HTTP 200; el modelo clasificó y revisó la primera consulta, y se confirmó inferencia local en ambas. Esta prueba corresponde al laboratorio original, no a una nueva ejecución de la versión pública. Las capturas anteriores fueron tomadas durante la ejecución real en el navegador.

<p align="right">(<a href="#readme-top">volver arriba</a>)</p>

## Arquitectura

```mermaid
flowchart TD
  A[Consulta del estudiante] --> B[Validador de alcance]
  B --> C[TinyLlama: elige un enfoque]
  C --> D[Catálogo de fichas]
  D --> E[Respuesta con fuentes]
```

El modelo elige una opción dentro de una lista pequeña; los textos y fuentes se construyen en el servidor. Las opciones de grado deben confirmarse con la universidad ante cambios normativos.

## Para empezar

### Prerequisitos

- Python 3.10 o 3.11 con PyTorch, Transformers y Flask.
- Espacio y memoria para TinyLlama; compatible con CPU, con GPU si está disponible.

### Instalación

```sh
git clone https://github.com/AlcoTalco/uli-guia-de-grado.git
cd uli-guia-de-grado
python -m venv .venv
python -m pip install -r requirements.txt
python descargar_modelo.py
python app.py
```

Activa el entorno virtual antes de instalar. Una sola descarga prepara la caché de Hugging Face. Abre `http://127.0.0.1:5077`. La inferencia se carga al recibir una pregunta válida. Consulta las [pruebas registradas](./evaluacion/resultados.md) para conocer el alcance y las limitaciones de la evaluación.

<p align="right">(<a href="#readme-top">volver arriba</a>)</p>

## Contribuir al proyecto

Si encuentras un error o tienes una idea para mejorar esta versión pública, puedes abrir un issue. Las contribuciones al código de esta demostración son bienvenidas. [Abrir un issue](https://github.com/AlcoTalco/uli-guia-de-grado/issues).

## Stack tecnológico

| Tecnología | Uso |
|---|---|
| Python y Flask | Backend y API |
| TinyLlama 1.1B / Transformers / PyTorch | Inferencia local |
| HTML, CSS y JavaScript | Interfaz de consulta |
| JSON | Fichas y fuentes |

<p align="right">(<a href="#readme-top">volver arriba</a>)</p>
