import ollama
import re

def get_advisory(district, syndrome, current_cases, baseline_avg, probability):
    """
    Generate health advisory using Ollama llama3.2 model.
    
    Args:
        district (str): District name
        syndrome (str): Syndrome type
        current_cases (int/float): Current week cases
        baseline_avg (float): Baseline average cases
        probability (float): Outbreak probability (0-1)
    
    Returns:
        dict: Advisory with severity, summary, and actions
    """
    
    # Convert probability to percentage
    prob_percent = int(probability * 100)
    
    # Create the prompt
    prompt = f"""You are a public health analyst. 
District: {district}
Syndrome: {syndrome}
Current week cases: {current_cases}
Baseline average: {baseline_avg}
Outbreak probability: {prob_percent}%

Respond in exactly this format:
SEVERITY: HIGH
SUMMARY: one sentence here
ACTIONS:
- action 1
- action 2  
- action 3"""
    
    try:
        # Call ollama with llama3.2
        response = ollama.generate(
            model='llama3.2',
            prompt=prompt,
            stream=False
        )
        
        response_text = response['response'].strip()
        
        # Parse the response
        advisory = _parse_advisory(response_text)
        return advisory
        
    except Exception as e:
        print(f"Error calling Ollama: {e}")
        return {
            "severity": "UNKNOWN",
            "summary": "Advisory generation failed",
            "actions": [
                "Monitor the situation closely",
                "Alert local health authorities",
                "Follow standard outbreak protocol"
            ]
        }

def _parse_advisory(response_text):
    """
    Parse the LLM response into structured format.
    """
    result = {
        "severity": "UNKNOWN",
        "summary": "",
        "actions": []
    }
    
    lines = response_text.split('\n')
    
    for i, line in enumerate(lines):
        line = line.strip()
        
        # Parse severity
        if line.startswith('SEVERITY:'):
            severity = line.replace('SEVERITY:', '').strip()
            result['severity'] = severity
        
        # Parse summary
        elif line.startswith('SUMMARY:'):
            summary = line.replace('SUMMARY:', '').strip()
            result['summary'] = summary
        
        # Parse actions
        elif line.startswith('ACTIONS:'):
            # Collect all action lines following this
            j = i + 1
            while j < len(lines):
                action_line = lines[j].strip()
                if action_line.startswith('- '):
                    action = action_line[2:].strip()
                    result['actions'].append(action)
                    j += 1
                elif action_line == '':
                    j += 1
                else:
                    break
            break
    
    # Ensure we have at least some defaults if parsing failed
    if not result['summary']:
        result['summary'] = "Unable to parse advisory summary"
    
    if not result['actions']:
        result['actions'] = [
            "Monitor the situation closely",
            "Alert local health authorities",
            "Follow standard outbreak protocol"
        ]
    
    return result

def get_executive_summary(flagged_list, week):
    """
    Generate a short (2-3 sentence) executive summary for a health officer
    given a list of flagged district/syndrome entries for a specific week.

    flagged_list: list of dicts with keys: district, syndrome, cases, prob
    week: int
    Returns: str (summary)
    """
    if not flagged_list:
        return f"Week {week} shows no flagged alerts across monitored districts."

    # Build a concise input list for the LLM
    items_text = []
    for e in flagged_list:
        try:
            items_text.append(f"{e['district']}: {e['syndrome']} — {e['cases']} cases, risk {int(e['prob']*100)}%")
        except Exception:
            # fallback for unexpected item shape
            items_text.append(str(e))

    prompt = (
        f"You are a concise public health analyst.\n"
        f"Week: {week}\n"
        f"Flagged districts and syndromes:\n"
        + "\n".join([f"- {it}" for it in items_text])
        + "\n\nWrite a 2-3 sentence executive summary for a district health officer. Be direct, factual, and prioritize immediate actions for the highest-risk districts."
    )

    try:
        response = ollama.generate(
            model='llama3.2',
            prompt=prompt,
            stream=False
        )

        text = response.get('response', '').strip()
        if not text:
            raise ValueError('Empty response from Ollama')

        # Return the LLM text directly (no rigid parsing needed)
        return text

    except Exception as e:
        print(f"Error calling Ollama for executive summary: {e}")
        # Fallback deterministic summary
        top3 = sorted(flagged_list, key=lambda x: x.get('prob', 0), reverse=True)[:3]
        top_desc = ", ".join([f"{t['district']} ({t['syndrome']})" for t in top3])
        return f"Week {week} shows increased activity in {len(flagged_list)} district(s), notably: {top_desc}. Recommend enhanced surveillance in high-risk districts and rapid case investigation."

if __name__ == "__main__":
    # Test the function
    test_advisory = get_advisory(
        district="Hubballi-Dharwad",
        syndrome="ILI",
        current_cases=45,
        baseline_avg=15.5,
        probability=0.78
    )
    
    print("Test Advisory:")
    print(test_advisory)
