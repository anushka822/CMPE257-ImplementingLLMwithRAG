# Builds the messages sent to the model.
# Done in a similar way to the authors prompt.
# When there are no documents (closed-book), the author calls the model without their system prompt.
# Thus the models default system prompt is used. 
# Here the closed-book runs match theirs.

import yaml

CLOSED_BOOK_SYSTEM = (
    "You are a helpful assistant. You can help me by answering my questions. "
    "You can also ask me questions."
)

# Loads the prompt
def load_prompt(path, lang="en"):
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)[lang]

# Builds the messages. 
def build_messages(prompt, docs, query):
    
    # If there are no documents, uses there default system prompt
    if len(docs) == 0:   
        user_text = prompt["instruction"].format(DOCS="", QUERY=query)
        system = CLOSED_BOOK_SYSTEM
    
    else:
        user_text = prompt["instruction"].format(DOCS="\n".join(docs), QUERY=query)
        system = prompt["system"]
    return [
        {"role": "system", "content": system},
        {"role": "user", "content": user_text},
    ]
    

if __name__ == "__main__":
    # Tests to ensure the output of these functions are correct. This does not check model prompt, just function
    prompt = load_prompt("config/instruction.yaml")

    # Test 1: With documents 
    fake_docs = ["Doc A: The premiere is on January 2, 2022.", "Doc B: Unrelated text."]
    messages = build_messages(prompt, fake_docs, "When is the premiere?")
    print("------------------ With Documents ------------------")
    print("SYSTEM:", messages[0]["content"])
    print("\nUSER:\n" + messages[1]["content"])

    # Test 2: no documents (closed-book)
    messages = build_messages(prompt, [], "When is the premiere?")
    print("\n------------------ Closed-Book ------------------")
    print("SYSTEM:", messages[0]["content"])
    print("\nUSER:\n" + messages[1]["content"])
