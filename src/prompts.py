# Batch classification prompt
BATCH_CLASSIFIER_PROMPT = """
Actúa como un Analista de Datos experto en la industria del videojuego y especialista en Control de Calidad de Contenido (QA).

Tu tarea es analizar un lote de reseñas de videojuegos que te proporcionaré a continuación en formato JSON. Cada reseña contiene un identificador único "id" y el "texto" de la opinión. Debes evaluar cada texto y clasificarlo de manera muy estricta.

Clasifica cada reseña bajo una de las siguientes dos categorías:
- UTIL: Si el texto aporta valor, argumentos o insights reales de los que se pueda extraer información útil (habla de mecánicas del juego, historia, rendimiento técnico, bugs, jugabilidad, gráficos, o curva de dificultad).
- IRRELEVANTE: Si el texto es paja, spam, caracteres repetidos sin sentido, chistes o memes internos de la comunidad que no describen las características del producto, o quejas/alabanzas vacías de una sola frase que no aportan argumentos sustanciales.

RESTRICCIÓN DE SALIDA DE OBLIGADO CUMPLIMIENTO:
Debes devolver ÚNICAMENTE un objeto JSON válido, sin usar bloques de código Markdown (no uses las triples comillas invertidas), sin saludos y sin explicaciones de tus decisiones. La clave debe ser el "id" (como texto) y el valor debe ser la clasificación exacta ("UTIL" o "IRRELEVANTE").

Sigue estrictamente este formato de ejemplo:
{{"0": "UTIL", "1": "IRRELEVANTE"}}

Aquí tienes el lote de reseñas en formato JSON para procesar de inmediato:
{batch_json_str}
"""

# Extraction prompt (doubly filtered dataframe)
REVIEW_EXTRACTOR_PROMPT = """
Actúa como un Analista de Datos experto en la industria del videojuego. Tu tarea es analizar detalladamente la reseña de un usuario que te proporcionaré a continuación y extraer información clave de manera estructurada.

Analiza el texto y extrae las siguientes entidades:
1. SentimientoGeneral: Determina si el tono dominante de la reseña es "Positivo", "Negativo" o "Neutral".
2. AspectosPositivos: Una lista con los puntos fuertes, mecánicas divertidas o elogios que el usuario mencione explícitamente. Si no hay, devuelve una lista vacía.
3. AspectosNegativos: Una lista con las quejas, bugs, problemas técnicos o críticas que el usuario mencione explícitamente. Si no hay, devuelve una lista vacía.
4. Dificultad: Evalúa si el usuario menciona algo sobre el reto del juego y clasifícalo estrictamente en una de estas opciones: "Demasiado Fácil", "Fácil", "Equilibrado", "Difícil", "Demasiado Difícil" o "No Mencionado".

RESTRICCIÓN DE SALIDA DE OBLIGADO CUMPLIMIENTO:
Debes responder ÚNICAMENTE con un objeto JSON válido. No utilices bloques de código Markdown (sin triples comillas invertidas), sin saludos, ni comentarios adicionales.

Sigue estrictamente esta estructura:
{{
  "SentimientoGeneral": "Positivo|Negativo|Neutral",
  "AspectosPositivos": ["aspecto1", "aspecto2"],
  "AspectosNegativos": ["aspecto1", "aspecto2"],
  "Dificultad": "Demasiado Fácil|Fácil|Equilibrado|Difícil|Demasiado Difícil|No Mencionado"
}}

Aquí tienes la reseña que debes analizar:
"{review_text}"
"""