#Published English results from Chen et al. (AAAI 2024), Table 1 and Table 3.

NOISE_RATES = [0.0, 0.2, 0.4, 0.6, 0.8]

# Table 1 (English): noise robustness accuracy (%)
NOISE_ACCURACY = {
    "ChatGPT": [96.33, 94.67, 94.00, 90.00, 76.00],
    "ChatGLM-6B": [93.67, 90.67, 89.33, 84.67, 70.67],
    "ChatGLM2-6B": [91.33, 89.67, 83.00, 77.33, 57.33],
    "Vicuna-7B-v1.3": [87.67, 83.33, 86.00, 82.33, 60.33],
    "Qwen-7B-Chat": [94.33, 91.67, 91.00, 87.67, 73.67],
    "BELLE-7B-2M": [83.33, 81.00, 79.00, 71.33, 64.67],
}

# Table 3 (English): (Rej exact match %, Rej* judged by ChatGPT %)
REJECTION = {
    "ChatGPT": (24.67, 45.00),
    "ChatGLM-6B": (9.00, 25.00),
    "ChatGLM2-6B": (10.33, 41.33),
    "Vicuna-7B-v1.3": (17.00, 33.33),
    "Qwen-7B-Chat": (31.00, 35.67),
    "BELLE-7B-2M": (5.67, 32.33),
}
