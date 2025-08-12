import requests

def preguntar_a_ollama(mensaje, modelo="deepseek-r1:8b"):
    # Configuración de la API
    # http://localhost:11434/api/generate -> Endpoint de chat que permite guardar historial pero payload es distinto
    url = "http://localhost:11434/api/generate"
    payload = {
        "model": modelo,
        "prompt": mensaje,
        "stream": False
    }

    response = requests.post(url, json=payload)

    if response.status_code == 200:
        return response.json()["response"]
    else:
        raise Exception(f"Error: {response.status_code} - {response.text}")

if __name__ == "__main__":
    pregunta = "¿Cuál es la capital de Francia?"
    respuesta = preguntar_a_ollama(pregunta)
    print("🤖 Respuesta del modelo:", respuesta)
