import re
import xml.etree.ElementTree as ET

def parse_xml_response(response_text):
    """
    Parse XML response to extract choice and reasoning.
    
    Args:
        response_text (str): The raw response from the LLM
        
    Returns:
        dict: Dictionary containing 'choice', 'reasoning', 'raw_response', and 'success'
    """
    result = {
        'choice': None,
        'reasoning': None,
        'raw_response': response_text,
        'success': False
    }
    
    try:
        # Try to extract XML from the response
        # Look for <response>...</response> tags
        xml_match = re.search(r'<response>.*?</response>', response_text, re.DOTALL)
        
        if xml_match:
            xml_string = xml_match.group(0)
            root = ET.fromstring(xml_string)
            
            # Extract choice
            choice_elem = root.find('choice')
            if choice_elem is not None and choice_elem.text:
                result['choice'] = choice_elem.text.strip().lower()
            
            # Extract reasoning
            reasoning_elem = root.find('reasoning')
            if reasoning_elem is not None and reasoning_elem.text:
                result['reasoning'] = reasoning_elem.text.strip()
            
            result['success'] = True
        else:
            # Try to find choice and reasoning without proper XML tags
            choice_match = re.search(r'<choice>\s*([a-d])\s*</choice>', response_text, re.IGNORECASE)
            reasoning_match = re.search(r'<reasoning>(.*?)</reasoning>', response_text, re.DOTALL | re.IGNORECASE)
            
            if choice_match:
                result['choice'] = choice_match.group(1).lower()
            if reasoning_match:
                result['reasoning'] = reasoning_match.group(1).strip()
            
            if choice_match or reasoning_match:
                result['success'] = True
    
    except Exception as e:
        print(f"Error parsing XML: {e}")
        # Last resort: try to extract any letter choice
        choice_fallback = re.search(r'\b([a-d])\b', response_text.lower())
        if choice_fallback:
            result['choice'] = choice_fallback.group(1)
            result['reasoning'] = "Could not parse reasoning from malformed response"
    
    return result

