# state.py
import os # interactuar con el sistema operativo, usamos para leer variables de entorno con os.environ.get()
from dotenv import load_dotenv # abre y lee tu archivo .env
from pathlib import Path # manejar rutas de archivos de forma inteligente
import reflex as rx
from groq import Groq

# Carga el .env desde la raíz del proyecto
load_dotenv(dotenv_path=Path(__file__).parent.parent / ".env")

"""
1. RUTA DONDE ESTAS PARADO dotenv_path=Path(__file__) = C:/Users/victo/Documents/mi_app/mi_app/state.py
2. Regresa una ruta antes .parent : C:/Users/victo/Documents/mi_app/mi_app/
3. Regresa una ruta mas antes .parent : C:/Users/victo/Documents/mi_app/
4. / ".env" : agrega el archivo al final: C:/Users/victo/Documents/mi_app/.env
"""

class State(rx.State):

    # The current question being asked.
    question: str

    # Keep track of the chat history as a list of (question, answer) tuples.
    chat_history: list[tuple[str, str]]

    @rx.event #define evento
    async def answer(self): 
        client = Groq(api_key=os.environ.get("GROQ_API_KEY")) #Es como "abrir una conexión" con el servicio de IA

        """
        Resumen visual
        .env  →  load_dotenv()  →  os.environ  →  os.environ.get()  →  Groq(api_key=...)
        📄            📖              🧠                🔍                   🤖
        archivo      lo lee        lo guarda         lo busca            lo usa
        """

        answer = "" #se acumula mis respuestas
        self.chat_history.append((self.question, answer))
        self.question = "" #Limpia el campo de texto del input, dejándolo vacío después de enviar la pregunta.
        yield

        """Le dice a Reflex: "actualiza el frontend ahora mismo". 
        Esto hace que el input se limpie visualmente antes de 
        continuar. Sin este yield, el usuario vería el input 
        limpio solo al final de todo.
        """

        #genere una respuesta usando
        stream = client.chat.completions.create(
            model="llama-3.3-70b-versatile",  # modelo gratuito 
            messages=[
                {"role": "user", "content": self.chat_history[-1][0]}
            ],
            stream=True,
        )

        #Itera por cada fragmento (chunk) que llega del modelo en streaming.
        for chunk in stream:
            if chunk.choices[0].delta.content: #verifica el contenidp del texto
                answer += chunk.choices[0].delta.content #se agrega a la variable
                self.chat_history[-1] = (
                    self.chat_history[-1][0],
                    answer,
                )
                yield



    """
    import os
    from openai import AsyncOpenAI
    from mi_app.openai_env import api_key
    
    
    
    @rx.event
    async def answer(self):
        # Our chatbot has some brains now!
        client = AsyncOpenAI(
            api_key = api_key
        )

        session = await client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "user", "content": self.question}
            ],
            stop=None,
            temperature=0.7,
            stream=True,
        )

    # Add to the answer as the chatbot responds.
        answer = ""
        self.chat_history.append((self.question, answer))

        # Clear the question input.
        self.question = ""
        # Yield here to clear the frontend input before continuing.
        yield

        async for item in session:
            if hasattr(item.choices[0].delta, "content"):
                if item.choices[0].delta.content is None:
                    # presence of 'None' indicates the end of the response
                    break
                answer += item.choices[0].delta.content
                self.chat_history[-1] = (
                    self.chat_history[-1][0],
                    answer,
                )
                yield"""