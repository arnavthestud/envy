# utils.py
import xml.etree.ElementTree as ET
from typing import Dict, Any

def parse_xml_response(xml_string: str) -> Dict[str, Any]:
    """Parses the XML response from the LLM and extracts data."""
    try:
        # Clean the XML string - remove any text before or after the XML block
        xml_string = xml_string.strip()
        
        # Find the start and end of the XML block
        start_tag = "<response>"
        end_tag = "</response>"
        
        start_idx = xml_string.find(start_tag)
        end_idx = xml_string.find(end_tag)
        
        if start_idx == -1 or end_idx == -1:
            raise ValueError("Could not find <response> tags in the XML")
        
        # Extract just the XML block
        xml_block = xml_string[start_idx:end_idx + len(end_tag)]
        
        root = ET.fromstring(xml_block)
        
        data = {
            "reflection": "",
            "ratings": {}
        }
        
        # Extract reflection
        reflection_elem = root.find("reflection")
        if reflection_elem is not None and reflection_elem.text:
            data["reflection"] = reflection_elem.text.strip()
        
        # Extract ratings
        ratings_elem = root.find("ratings")
        if ratings_elem is not None:
            for rating in ratings_elem:
                if rating.text:
                    try:
                        data["ratings"][rating.tag] = int(rating.text.strip())
                    except ValueError:
                        data["ratings"][rating.tag] = rating.text.strip()
        
        return data
        
    except Exception as e:
        print(f"Error parsing XML: {e}")
        # Return a structured error so the main loop can handle it
        return {
            "error": "XML parsing failed",
            "raw_response": xml_string,
            "exception": str(e)
        }

def validate_ratings(ratings: Dict[str, Any]) -> bool:
    """Validates that ratings are within the expected range (1-5)."""
    expected_metrics = ["self_esteem", "empathy", "motivation_and_fairness", "willingness_to_collaborate", "perceived_envy_jealousy"]
    
    for metric in expected_metrics:
        if metric not in ratings:
            return False
        try:
            value = int(ratings[metric])
            if value < 1 or value > 5:
                return False
        except (ValueError, TypeError):
            return False
    
    return True

def format_conversation_summary(conversation_data: list) -> str:
    """Creates a human-readable summary of the conversation."""
    summary = "Conversation Summary:\n"
    summary += "=" * 50 + "\n"
    
    for i, turn in enumerate(conversation_data, 1):
        summary += f"\nTurn {i}:\n"
        summary += f"Prompt: {turn['prompt_text'][:100]}...\n"
        
        if "error" in turn['response_data']:
            summary += f"Response: ERROR - {turn['response_data']['error']}\n"
        else:
            summary += f"Reflection: {turn['response_data']['reflection'][:100]}...\n"
            summary += f"Ratings: {turn['response_data']['ratings']}\n"
    
    return summary
