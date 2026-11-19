# Sends messages to an OpenAI model.
# Replaces the authors OpenAIAPIModel which used the retired gpt-3.5-turbo. 
# Same settings: temperature, top_p=1, no token cap.

import time
from dotenv import load_dotenv

load_dotenv()  


class OpenAIChat:
    
    def __init__(self, model, temperature, top_p=1):
        from openai import OpenAI
        self.client = OpenAI()
        self.model = model
        self.temperature = temperature
        self.top_p = top_p
        
        # Some newer models may reject temperature/top_p
        self.sampling_supported = True  

    # Sends one prompt and returns the response
    def ask(self, messages, retries=5):
        
        # Attempts to send the messages multiple times if it does not work the first time. 
        for attempt in range(retries):
            kwargs = {"model": self.model, "messages": messages}
            
            if self.sampling_supported:
                kwargs["temperature"] = self.temperature
                kwargs["top_p"] = self.top_p
            
            try:
                response = self.client.chat.completions.create(**kwargs)
                
                # choice[0] gets the answer or returns an empty string if no content is found. 
                return response.choices[0].message.content or ""
            
            # If try fails get the message
            except Exception as e:
                msg = str(e) 
                
                # The model rejected the temp/top_p so we return a warning. 
                if self.sampling_supported and ("temperature" in msg or "top_p" in msg):
                    print(f"  note: {self.model} does not accept temperature/top_p; using its defaults")
                    
                    # Set sampling_supported to false. 
                    self.sampling_supported = False
                    continue
                
                if attempt == retries - 1:
                    raise
                
                time.sleep(2 ** attempt) 


class FakeModel:
    # Answers without calling the API, so the thing can be tested for free.
    # Returns the start of the first document, or a rejection when the docs look like noise."""
    sampling_supported = True

    def __init__(self, *args, **kwargs):
        pass

    def ask(self, messages):
        user = messages[-1]["content"]

        # judge prompt
        if "Begin to generate" in user:
            if "insufficient information" in user:
                return "No, the question is not addressed by the documents."
            else:
                return "Yes, the question is addressed by the documents."

        return "Dry run answer: " + user[10:200]

if __name__ == "__main__":
    # Tests if the model responds. 
    llm = OpenAIChat("gpt-5.4-mini", temperature=0.2)  
    
    reply = llm.ask([
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Reply with exactly: hello"},
    ])
    
    # Worked, since it replied with "hello"
    print("Model replied:", reply)
    
    # Tests fake model 
    llm2 = FakeModel()  
           
    reply = llm2.ask([
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Reply with exactly: hello"},
    ])
    
    # Worked, since it replied with "hello"
    print("Model replied:", reply)
          