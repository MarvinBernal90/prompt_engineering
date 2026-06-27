# Pipeline de Procesamiento de Reseñas de Videojuegos (QA y Extracción de Datos con IA)

Este proyecto implementa un pipeline de datos modular diseñado para limpiar, filtrar y extraer información estructurada a partir de un conjunto de datos bruto que contiene 20,000 reseñas de videojuegos.

El objetivo principal es desarrollar una estrategia de **Ingeniería de Prompts (Prompt Engineering)** capaz de procesar contenido complejo generado por usuarios, operando de manera sistemática bajo las estrictas restricciones de rendimiento y límite de tokens de la **API de Gemini (Plan Gratuito)**.

---

## 🎯 Objetivos del Proyecto

1. **Preprocesamiento Determinista:** Aislar las 1000 reseñas más largas para enfocarnos en las entradas que tienen más información (y que potencialmente contienen más ruido).
2. **Control de Calidad Basado en IA (Fase 2):** Filtrar el dataset mediante instrucciones a un LLM para clasificar y distinguir entre comentarios cualitativos de alto valor (`UTIL`) y contenido irrelevante como spam, memes o repeticiones vacías (`IRRELEVANTE`).
3. **Extracción Estructurada de Entidades (Fase 3):** Automatizar la extracción de información sobre los datos limpios, generando un esquema JSON explícito que mapee el sentimiento, los aspectos positivos/negativos y la dificultad del juego.

---

## 📂 Estructura del Repositorio y Módulos

Para este proyecto hemos descartado el diseño de un script único o monolítico, optando en su lugar por una arquitectura limpia y desacoplada:

```text
prompt_engineering/
├── data/
│   ├── raw/
│   │   └── videogames_reviews.csv      # Dataset original de entrada
│   └── processed/
│       └── videogames_insights_final.json # Archivo JSON final estructurado
├── src/
│   ├── __init__.py
│   ├── eda.py                          # Carga de datos y perfilado estadístico
│   ├── prompts.py                      # Plantillas centralizadas de prompts en español
│   └── llm_client.py                   # Conexión con el SDK de Gemini y lógica de lotes (batches)
├── .env                                # Almacenamiento seguro de la API Key
├── main.py                             # Orquestador del pipeline (Punto de entrada principal)
├── pyproject.toml                      # Configuración del proyecto con UV
└── README.md                           # Documentación del proyecto
```

## 📄 Desglose de Módulos:main.py

-- El Orquestador. Coordina el flujo de ejecución, transfiere los DataFrames entre los distintos módulos, crea la estructura de directorios y se encarga del guardado final de los archivos.

-- src/eda.py: Se ocupa de la exploración inicial con Pandas. Realiza la limpieza de valores nulos y utiliza el método .nlargest() para segmentar la muestra. Funciona completamente en la memoria local para evitar costes innecesarios de API.

-- src/prompts.py: Aísla las instrucciones del sistema del código Python. Los prompts se han redactado en español, utilizando delimitadores estrictos para el formato.

-- src/llm_client.py: Gestiona el ciclo de vida del cliente de Gemini. Implementa respuestas estructuradas en JSON (response_mime_type="application/json"), controla los límites de peticiones de la API y fusiona los estados de los DataFrames locales con las salidas del LLM.

## ⚙️ Decisiones Arquitectónicas y Justificación (Límites de Tarifa y Restricciones)

Trabajar en un pipeline de producción con una cuenta de nivel gratuito exige adaptarse estrictamente a una serie de limitaciones físicas. A continuación, detallamos la justificación técnica de los parámetros configurados en src/llm_client.py y main.py:

### 1. Selección del Tamaño de Lote (batch_size = 50 para la Fase 2)

-- Justificación: El plan gratuito de Gemini impone una restricción estricta de solicitudes por día (RPD). Procesar las 1000 reseñas una por una requeriría 1000 llamadas a la API, lo que agotaría por completo nuestra cuota diaria y detendría la ejecución del script.

-- Estrategia: Agrupar 50 reseñas por cada llamada reduce la ejecución de 1000 a solo 20 solicitudes totales, manteniéndose cómodamente dentro del cupo diario.

-- Gestión de Tokens (TPM): Las reseñas son extensas (=2,849$ caracteres / 712 tokens en promedio). Un lote de 50 envía aproximadamente 36,000 tokens por solicitud, una cifra que se ajusta bien al límite de 250,000 TPM (Tokens por Minuto) del modelo gemini-2.5-flash-lite.

### 2. Protecciones contra el Límite de Peticiones (time.sleep(13))

-- Justificación: Los límites del plan gratuito restringen las solicitudes a un rango de entre 5 y 10 RPM (Solicitudes por Minuto) según el endpoint del modelo. Si el bucle de Python se ejecutara de forma continua sin pausas, provocaría inmediatamente un error 429 RESOURCE_EXHAUSTED.

-- Estrategia: Hemos introducido una pausa de time.sleep(13) entre el procesamiento de cada lote. Esto garantiza que la ejecución se mantenga de forma constante por debajo de las 5 solicitudes por minuto, evitando la saturación y asegurando que el script finalice sin interrupciones.

### 3. Separación de Responsabilidades y Selección de Modelos

-- Fase 2 (Filtrado): Se utiliza gemini-2.5-flash-lite. La clasificación es una tarea de baja carga cognitiva que requiere un mapeo binario rápido (UTIL o IRRELEVANTE). El uso de un modelo ligero reduce drásticamente la latencia.

-- Fase 3 (Extracción): Se emplea gemini-2.5-flash. La extracción de conceptos detallados (como listas anidadas para pros/contras y la evaluación de matices en el tono) requiere capacidades lingüísticas superiores.

-- Ventana de Seguridad (max_reviews_to_process=12): La Fase 3 procesa los datos limpios de manera secuencial (uno a uno) para que el modelo no pierda el contexto. Limitamos este bloque a 12 filas para garantizar que todo el pipeline se complete con éxito en una sola sesión de desarrollo, protegiendo la capacidad restante de nuestra API diaria.

### 4. Tolerancia a Fallos (Bloques try-except)

-- Justificación: En entornos reales de desarrollo son comunes los picos de error 503 UNAVAILABLE debido a la alta demanda en los servidores externos.

-- Estrategia: La arquitectura envuelve todas las llamadas de red en bloques estructurados de manejo de errores. Si un paquete falla o un JSON llega ligeramente corrupto, el pipeline registra el fallo en el log, marca esa fila como IRRELEVANTE por seguridad de los datos y continúa con la siguiente sin romper el estado general de la ejecución.

### 5. Fusión Eficiente de Estados (Optimización Híbrida de Datos)

-- Justificación: La práctica requiere que el esquema JSON final incluya el campo "Recomendado".

-- Estrategia: En lugar de enviar los textos originales de valoración al LLM y gastar tokens pidiéndole que extraiga ese campo, mantenemos dicha información en la memoria local dentro del DataFrame de Pandas. Una vez que el LLM devuelve los metadatos extraídos, Python realiza una fusión en memoria mapeando el estado original con el JSON generado (extracted_data["Recomendado"] = row['Valoración']). Esto reduce el consumo de tokens en aproximadamente un 15% durante la Fase 3.

## Instrucciones de Ejecución

1. Asegúrate de tener instalado uv en tu entorno o subsistema Linux (WSL).

2. Clona el proyecto y configura tus credenciales en un archivo .env en la raíz del directorio:

```Text
GEMINI_API_KEY="TU_API_KEY_AQUÍ"
```

3. Sincroniza el entorno y ejecuta el orquestador utilizando uv:

```Bash
uv run main.py
```

4. Revisa la estructura y los resultados generados:

```Bash
cat data/processed/videogames_insights_final.json
```