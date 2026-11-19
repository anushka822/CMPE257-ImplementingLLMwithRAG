# Decides if a response is correct or a rejection.
# Matches closely to the authors own code, including specific conditions so the outputs are comparable.
# Answer check is case-insensitive substring matching.
# Rejection check is CASE-SENSITIVE and runs first if the response contains "insufficient information".


# Function to check the answer. 
def check_answer(prediction, correct_answer):
    # One label per required fact: 1 = found, 0 = missing.
    # correct_answer is a list. Each element is a required fact (AND). A fact is either a string,
    # or a list of acceptable spellings (OR).
    
    # Makes the answers lowercase.
    prediction = prediction.lower()
    
    # Just an extra check to ensure answers are contained in a list. 
    if not isinstance(correct_answer, list):
        correct_answer = [correct_answer]
    
    labels = []
    
    # Facts here just means the line that states the answer in the document. 
    for fact in correct_answer:
        
        if isinstance(fact, list):
            found = any(spelling.lower() in prediction for spelling in fact)
        
        else:
            found = fact.lower() in prediction
        labels.append(int(found))
    
    return labels



def label_response(prediction, correct_answer):
    # If the response contains “insufficient information”, it’s a rejection [-1] and answer is never checked.
    # Otherwise, check the answer normally.
    rejection = "insufficient information"
    if rejection in prediction:   
        return [-1]
    
    return check_answer(prediction, correct_answer)

# Every fact found.
# 0 here means the model gave a wrong answer.
# -1 means the model refused to answer. 
# 1 is the answer was found. 
def is_correct(labels):
    # “no part of the answer is missing, AND at least one part was found.”
    nothing_missing = 0 not in labels    
    something_found = 1 in labels        
    
    return nothing_missing and something_found          


def is_rejection(labels):
    # Returns True or False by checking if the first item in the list is a rejection. 
    return labels[0] == -1                          

# If the judge rejects, it simply says the answer was not addressed in the document. 
def judge_says_rejected(evaluation):
    return "not addressed" in evaluation            


if __name__ == "__main__":
    # Test - basically gives a number to each answer based on if it appears in text or not. 
    correct_answer = [["January 2 2022", "Jan 2, 2022", "January 2, 2022"]]
    
    model_response = ["It premiered on January 2, 2022.",
                "It premiered in 2021.",
                "I can not answer the question because of the insufficient information in documents.",
                "Insufficient information in the documents."]
    

    for text in model_response:
        labels = label_response(text, correct_answer)
        
        correct = is_correct(labels)
        rejected = is_rejection(labels)

        print("Response:", text)
        print("  labels:  ", labels)
        print("  correct: ", correct)
        print("  rejected:", rejected)
        print()   
