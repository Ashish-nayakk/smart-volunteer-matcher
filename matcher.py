import sqlite3
import math
from collections import Counter
from database import get_all_volunteers, get_all_campaigns, add_match, clear_matches

def text_to_word_bag(text):
    """Convert text to a dictionary of word frequencies (lowercase, split)"""
    words = text.lower().split()
    return Counter(words)

def cosine_similarity_words(bag1, bag2):
    """Compute cosine similarity between two word frequency dictionaries"""
    # Get all unique words
    all_words = set(bag1.keys()) | set(bag2.keys())
    
    # Build vectors
    vec1 = [bag1.get(word, 0) for word in all_words]
    vec2 = [bag2.get(word, 0) for word in all_words]
    
    # Compute dot product and magnitudes
    dot_product = sum(a * b for a, b in zip(vec1, vec2))
    mag1 = math.sqrt(sum(a * a for a in vec1))
    mag2 = math.sqrt(sum(b * b for b in vec2))
    
    if mag1 == 0 or mag2 == 0:
        return 0.0
    return dot_product / (mag1 * mag2)

def compute_matches_for_all():
    """Compute match scores using simple word-based cosine similarity (no ML libraries)"""
    
    volunteers = get_all_volunteers()
    campaigns = get_all_campaigns()
    
    if not volunteers or not campaigns:
        return
    
    clear_matches()
    
    for volunteer in volunteers:
        # Build text from volunteer fields
        volunteer_text = f"{volunteer['skills']} {volunteer['interests']} {volunteer['location']} {volunteer['availability']}"
        volunteer_bag = text_to_word_bag(volunteer_text)
        
        for campaign in campaigns:
            campaign_text = f"{campaign['title']} {campaign['description']} {campaign['required_skills']} {campaign['category']} {campaign['location']}"
            campaign_bag = text_to_word_bag(campaign_text)
            
            score = cosine_similarity_words(volunteer_bag, campaign_bag)
            
            if score > 0.05:  # Low threshold, keep all meaningful matches
                add_match(volunteer['id'], campaign['id'], score)