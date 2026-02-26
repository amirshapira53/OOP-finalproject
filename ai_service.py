from ollama import Client

def ask_local_ai(user_question):
    client = Client(host='http://localhost:11434')
    model_name = "llama3.2:1b" # או כל מודל אחר שהורדת
    
    try:
        response_stream = client.chat(model=model_name, messages=[
            {
                'role': 'system',
                'content': 'You are a helpful personal financial advisor.'
            },
            {
                'role': 'user',
                'content': user_question, 
            }, 
        ], stream=True)

        for piece in response_stream:
            # הפקודה yield מאפשרת להחזיר חלק מהתשובה מבלי לסיים את הפונקציה, וכך ניתן לקבל את התשובה בזרם בזמן אמת.
            yield piece['message']['content']
            
    except Exception as e:
        yield f"[Error connecting to Ollama. Make sure Docker/Ollama is running. Details: {e}]"