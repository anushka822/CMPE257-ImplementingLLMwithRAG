# Loads RGB and picks the 5 documents for each question at any given noise ratio. 
# When there are not enough positive documents available negative documents are used.
# Follows the same logic as the authors project when it comes to document selection. 
import json
import math
import random

# Loads questions line by line and returns them
def load_questions(path):
    questions = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                questions.append(json.loads(line))
    return questions

# Assigns positive documents (contains answer) and negative documents (noise/no answer) based on noise ratio.
# Follows authors original preprocess data logic.
def build_docs(instance, noise_rate, seed, passage_num=5):
   
    pos = instance["positive"]
    neg = instance["negative"]
    
    # Calculates how many documents to assign based on total documents given and the noise rate. 
    # For example, 5 documents with a noise rate of 0.4, will contain two negative documents. 
    num_neg = math.ceil(passage_num * noise_rate)  
    
    # Number of positive documents determined based on total - negative documents. 
    num_pos = passage_num - num_neg                
    
    # Noise ratio of 1 indicates that there is 100% noise (only contains negative documents). 
    if noise_rate >= 1.0:          
        num_neg = passage_num
        num_pos = 0
    
    # If there are not enough negative documents, replace with positive documents.
    elif num_neg > len(neg):                        
        num_neg = len(neg)
        num_pos = passage_num - num_neg
    
    # If there are not enough positive documents, replace with negative documents
    elif num_pos > len(pos):                      
        num_pos = len(pos)
        num_neg = passage_num - num_pos   
        
    # Lists are ranked so we take the top ones
    chosen_pos = pos[:num_pos]                   
    chosen_neg = neg[:num_neg]
    
    # Final list of documents chosen for a question
    docs = chosen_pos + chosen_neg
    
    # Random seed per question, like the authors
    rng = random.Random(seed)    
    
    # So the document with the answer isn't always first.                   
    rng.shuffle(docs)   
    
    # Returns the documents chosen, the number of positive and negative documents.                             
    return docs, len(chosen_pos), len(chosen_neg)


if __name__ == "__main__":
    # Testing: How many negative and positive documents the first question gets at each noise ratio.
    questions = load_questions("dataset/en.json")
    q = questions[0]
    
    for noise in [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]:
        docs, pos, neg = build_docs(q, noise, seed=2333)
        print(f"noise ratio {noise}: {pos} positive, {neg} negative")
