import cv2
import numpy as np
# pyrefly: ignore [missing-import]
from paddleocr import PaddleOCR
import re

# Initialize PaddleOCR globally so it loads the model once on startup
ocr = PaddleOCR(use_angle_cls=True, lang='en')

NUM_WORDS = {
    'zero': 0, 'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9,
    'ten': 10, 'eleven': 11, 'twelve': 12, 'thirteen': 13, 'fourteen': 14, 'fifteen': 15, 'sixteen': 16, 
    'seventeen': 17, 'eighteen': 18, 'nineteen': 19,
    'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90,
    'hundred': 100
}

def convert_words_to_digits(text: str) -> str:
    """Converts english word numbers (e.g., 'seventeen') to digits ('17') in a string."""
    tokens = re.split(r'(\W+)', text)
    result = []
    current_val = 0
    in_number = False
    
    for token in tokens:
        lower_token = token.lower()
        if lower_token in NUM_WORDS:
            in_number = True
            val = NUM_WORDS[lower_token]
            if val == 100:
                if current_val == 0: current_val = 1
                current_val *= 100
            else:
                current_val += val
        elif lower_token == 'and' and in_number:
            continue # ignore "and" in phrases like "one hundred and five"
        else:
            if in_number:
                result.append(str(current_val))
                current_val = 0
                in_number = False
            result.append(token)
            
    if in_number:
        result.append(str(current_val))
        
    return "".join(result)

def preprocess_image(image_bytes: bytes) -> np.ndarray:
    nparr = np.frombuffer(image_bytes, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    
    # Upscale the image to make small text more readable
    img = cv2.resize(img, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    
    # Convert to grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # Median filter to remove salt and pepper noise
    blur = cv2.medianBlur(gray, 3)
    
    return blur

def extract_sg_home_number(ocr_result) -> str:
    if not ocr_result or not ocr_result[0]:
        return "No text detected"
    
    # Extract raw text lines and immediately convert any word-numbers to digits
    lines = [convert_words_to_digits(res[1][0]) for res in ocr_result[0]]
    full_text = " ".join(lines)
    
    # 1. Look for standard format like #12-345, 12-345, # 12 - 345, 12 - 345, 12 / 345
    # We added \/ to the regex to handle slash separators like "6 / 67"
    match = re.search(r'#?\s*(\d{1,3})\s*[-\/]\s*(\d{1,5})', full_text)
    if match:
        return f"#{match.group(1)}-{match.group(2)}"
        
    # 2. Heuristics if they are on separate lines or mixed with other text
    numbers = []
    for line in lines:
        # Find all sequences of digits
        nums = re.findall(r'\d+', line)
        for n in nums:
            # We ignore numbers that are too long to be floor/unit (e.g. postal codes)
            if len(n) <= 5: 
                numbers.append(n)
                
    if len(numbers) >= 2:
        # If we found multiple standalone numbers, assume the first two are floor and unit
        return f"#{numbers[0]}-{numbers[1]}"
        
    if len(numbers) == 1:
        # Only found one number, as requested, return just the unit number
        return f"#{numbers[0]}"
        
    return "No valid number format found"

def process_image_ocr(image_bytes: bytes, data_format: str) -> str:
    img = preprocess_image(image_bytes)
    result = ocr.ocr(img, cls=True)
    
    if data_format == "SG Home Number":
        return extract_sg_home_number(result)
    else:
        # Raw Text
        if not result or not result[0]:
            return ""
        lines = [res[1][0] for res in result[0]]
        return "\n".join(lines)
