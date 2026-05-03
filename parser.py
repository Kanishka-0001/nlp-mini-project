import re
import spacy
from typing import Dict


try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    print("Downloading language model for the spacy POS tagger...")
    from spacy.cli import download
    download("en_core_web_sm")
    nlp = spacy.load("en_core_web_sm")

def parse_ingredient(ingredient_str: str) -> Dict[str, str]:
    """
    Parses a messy, free-text recipe line into its components:
    Quantity, Unit, Preparation, and Item.
    """
    result = {
        "Quantity": None,
        "Unit": None,
        "Preparation": None,
        "Item": None
    }
    
    
    qty_pattern = re.compile(r'^\s*(about\s+|approx\.\s+|approximately\s+)?(\d+\s+\d+/\d+|\d+/\d+|\d+\.\d+|\d+|a|an|half)\b', re.IGNORECASE)
    qty_match = qty_pattern.search(ingredient_str)
    
    if qty_match:
       
        val = qty_match.group(2).lower()
        if val in ['a', 'an']:
            result["Quantity"] = "1"
        elif val == 'half':
            result["Quantity"] = "1/2"
        else:
            result["Quantity"] = val
            
        
        ingredient_str = ingredient_str[:qty_match.start()] + ingredient_str[qty_match.end():]
        
   
    units = [
        r'cups?', r'c\.?',
        r'tablespoons?', r'tbsp\.?', r'tbs\.?', 
        r'teaspoons?', r'tsp\.?', 
        r'ounces?', r'oz\.?', 
        r'pounds?', r'lbs?\.?', 
        r'grams?', r'g\.?', 
        r'kilograms?', r'kg\.?',
        r'milliliters?', r'ml\.?', 
        r'liters?', r'l\.?', 
        r'quarts?', r'qt\.?', 
        r'pints?', r'pt\.?', 
        r'gallons?', r'gal\.?', 
        r'fluid ounces?', r'fl\s*oz\.?', 
        r'dash(es)?', r'pinch(es)?',
        r'slices?', r'pieces?', r'cloves?', r'packages?', r'pkgs?', r'cans?', r'bottles?', r'jars?'
    ]
    
    unit_pattern = re.compile(r'^\s*(of\s+)?(' + '|'.join(units) + r')\b\s*(of\s+)?', re.IGNORECASE)
    unit_match = unit_pattern.search(ingredient_str)
    
    if unit_match:
        result["Unit"] = unit_match.group(2).lower()
        ingredient_str = ingredient_str[:unit_match.start()] + ingredient_str[unit_match.end():]
   
    ingredient_str = re.sub(r'^\s*of\s+', '', ingredient_str, flags=re.IGNORECASE).strip(' ,;-')
    
   
    doc = nlp(ingredient_str)
    
    prep_tokens = []
    item_tokens = []
    
    prep_adjectives = [
        'boneless', 'skinless', 'peeled', 'seeded', 'fresh', 'dried', 
        'frozen', 'thawed', 'cooked', 'raw', 'unsalted', 'salted',
        'small', 'medium', 'large', 'extra-large', 'whole', 'halved',
        'organic', 'canned'
    ]

    for token in doc:
       
        if token.pos_ == 'PUNCT':
            continue
            
        is_prep = False
       
        if token.pos_ in ['VERB', 'ADV']:
            is_prep = True
  
        elif token.pos_ == 'ADJ':
            if token.head.pos_ == 'VERB':
                is_prep = True
            elif token.lemma_.lower() in prep_adjectives:
                is_prep = True
                
        if is_prep:
            prep_tokens.append(token.text)
        else:
          
            if token.pos_ != 'DET' and token.text.lower() not in ['a', 'an', 'the']:
                item_tokens.append(token.text)

  
    if prep_tokens:
        result["Preparation"] = " ".join(prep_tokens)
        
    if item_tokens:
        result["Item"] = " ".join(item_tokens)

    return result

if __name__ == "__main__":
    print("-" * 80)
    print("RECIPE INGREDIENT PARSER")
    print("Paste or type all your ingredients below (one per line).")
    print("When you are finished, press Enter on a BLANK LINE to generate the table.")
    print("-" * 80)
    
    ingredients = []
    
    
    while True:
        try:
            line = input().strip()
        except EOFError:
            break
            
        if line == "" or line.lower() == 'done':
            if ingredients:
                break  
            else:
                continue 
        ingredients.append(line)
        
    
    print("\n" + "=" * 110)
    print("PARSED RESULTS")
    print("=" * 110)
    
    # Table Header
    print(f"{'QUANTITY':<12} | {'UNIT':<15} | {'PREPARATION':<25} | {'ITEM'}")
    print("-" * 110)
    
  
    for ingredient in ingredients:
        parsed = parse_ingredient(ingredient)
        
        qty = str(parsed['Quantity'] or '-')
        unit = str(parsed['Unit'] or '-')
        prep = str(parsed['Preparation'] or '-')
        item = str(parsed['Item'] or '-')
        
        print(f"{qty:<12} | {unit:<15} | {prep:<25} | {item}")
        
    print("=" * 110)
