# -*- coding: utf-8 -*-
"""
Created on Wed Nov 6 17:12:43 2024

@author: sila
"""

import requests
import json


def ask_tinyllama(prompt):
    url = "http://localhost:11434/api/generate"
    payload = {
        "model": "tinyllama",
        "prompt": prompt,
        "stream": False  # Set to False for whole answer in one chunk
    }

    response = requests.post(url, json=payload)

    if response.status_code == 200:
        return response.json().get('response')
    else:
        return f"Fejl: {response.status_code}"

def ask_tinyllama_stream(prompt):
    url = "http://localhost:11434/api/generate"
    payload = {
        "model": "tinyllama",
        "prompt": prompt,
        "stream": True  # Stream answer
    }

    # Using stream=True
    response = requests.post(url, json=payload, stream=True)

    full_answer = ""

    # Each line is read
    for line in response.iter_lines():
        if line:
            # Decode line
            chunk = json.loads(line.decode('utf-8'))
            content = chunk.get('response', '')

            print(content, end='', flush=True)  # Write words as they come
            full_answer += content

            # Stop when Ollama say it is done...
            if chunk.get('done'):
                break

    return full_answer


# Call the function
answer = ask_tinyllama_stream("Explain what an API is.")

# Hent svaret
# answer = ask_tinyllama("Explain what an API is and what API calls are.")
print(answer)
