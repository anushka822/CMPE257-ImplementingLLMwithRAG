# All of the projects parameters are in this file.
# Many were borrowed from the original authors works to recreate the experiment. 

# Dataset
DATA_PATH = "dataset/en.json" 

# Prompt              
PROMPT_PATH = "config/instruction.yaml"  

# This is where final results are stored
RESULTS_DIR = "results"
FIGURES_DIR = "figures"

# Amount of documents taken in by model per question
PASSAGE_NUM = 5

# Noise robustness experiment metric. The higher the noise rate, the more negative documents it contains.                           
NOISE_RATES = [0.0, 0.2, 0.4, 0.6, 0.8]  
REJECTION_NOISE_RATE = 1.0               
SEED = 2333                              

# Models used for this experiment
MODELS = ["gpt-5.4-mini", "gpt-4o-mini", "gpt-5.4-nano", "gpt-4.1-mini", "gpt-6-luna"]              
JUDGE_MODEL = "gpt-5.4-mini"             

# Authors githubs README gave an example with a temp of 0.2.
TEMPERATURE = 0.2                        
TOP_P = 1  
            
# 0 temp means repeatable.                
JUDGE_TEMPERATURE = 0                   

# parallel API requests for speed
MAX_WORKERS = 5                          
