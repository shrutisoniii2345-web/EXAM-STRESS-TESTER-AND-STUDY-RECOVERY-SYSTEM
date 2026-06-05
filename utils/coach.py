import urllib.request
import json

def generate_local_coach_response(score, category_info, components):
    """
    Generates a highly personalized, warm, and professional coach response locally.
    Outputs motivational + practical advice based on the specific metrics.
    """
    category = category_info["category"]
    
    # Identify the top stress contributors
    sorted_comps = sorted(
        components.items(), 
        key=lambda x: x[1]["contribution"], 
        reverse=True
    )
    primary_stressor = sorted_comps[0][0]
    secondary_stressor = sorted_comps[1][0]
    
    # 1. Custom introduction quotes based on stress
    if score <= 30.0:
        quote = "“The secret of getting ahead is getting started.” — Mark Twain"
        intro = (
            f"Hello! I am your Exam Stress Coach. You are in a **very strong position** right now. "
            f"Your stress level is at {score}%, which is comfortably low. This indicates you have built a solid foundation. "
            f"Let's focus on maintaining this peak state and avoiding late-stage complacency."
        )
    elif score <= 60.0:
        quote = "“Action is the foundational key to all success.” — Pablo Picasso"
        intro = (
            f"Welcome! Your stress score is {score}%. You are experiencing **balanced stress** (optimal eustress). "
            f"This is actually a productive zone! It keeps you alert and active. Our goal now is to channel this energy "
            f"into structured revisions while ensuring you get sufficient recovery time."
        )
    elif score <= 80.0:
        quote = "“It's not the load that breaks you down, it's the way you carry it.” — Lou Holtz"
        intro = (
            f"Hi there. Let's take a deep breath. Your stress is at {score}%, which puts you in the **high stress warning zone**. "
            f"You might be feeling overwhelmed or starting to lose focus. Don't worry—this is completely reversible. "
            f"We are going to make strategic adjustments to your study plan to relieve the pressure immediately."
        )
    else:
        quote = "“Within you there is a stillness and a sanctuary to which you can retreat at any time.” — Hermann Hesse"
        intro = (
            f"Listen to me carefully: stop, reset, and take a moment. Your score of {score}% is in the **burnout risk category**. "
            f"Your nervous system is working overtime, which actually blocks your brain's memory retrieval. "
            f"Right now, rest is not a waste of time—it is your most strategic study move. We need to cool down and recover."
        )

    # 2. Diagnosing stressors
    diagnose_map = {
        "syllabus_completion": "low syllabus completion. You feel like there is too much left to read and not enough time.",
        "exam_urgency": "the immediate proximity of the exam date. The countdown is creating time panic.",
        "sleep_deprivation": "severe sleep deprivation. Fatigue is multiplying your anxiety and lowering your cognitive endurance.",
        "anxiety": "high self-rated anxiety and fear of exam results. Worrying about the outcome is draining your present energy.",
        "mock_trend": "discouraging mock test results. Your brain is interpreting stable or declining scores as failure, causing performance anxiety."
    }
    
    stress_desc = f"Looking at your metrics, your stress is primarily driven by **{diagnose_map.get(primary_stressor, 'preparation pressure')}**"
    if components[secondary_stressor]["contribution"] > 10:
        stress_desc += f" and compounded by **{diagnose_map.get(secondary_stressor, 'general fatigue')}**."
    else:
        stress_desc += "."

    # 3. Actionable Coaching Advice
    advice_list = []
    
    # Specific advice based on the top stressors
    if primary_stressor == "syllabus_completion":
        advice_list.append("👉 **Triage your syllabus**: Implement the Pareto (80/20) rule. Review high-yield topics from past papers first. Stop opening new topics; lock in what you already know.")
    elif primary_stressor == "exam_urgency":
        advice_list.append("👉 **One day at a time**: Break down the remaining days into tiny half-day increments. Don't look at the mountain; just look at the step in front of you.")
    elif primary_stressor == "sleep_deprivation":
        advice_list.append("👉 **Prioritize Sleep**: Sleep is where memory consolidation happens. If you study for 10 hours but sleep for 4, you will forget up to 40% of what you reviewed. Commit to a hard cutoff time for study.")
    elif primary_stressor == "anxiety":
        advice_list.append("👉 **Anxiety Release**: Practice the 4-7-8 breathing technique or write down all your fears on a physical piece of paper, then fold it and put it away. Externalizing worry calms the amygdala.")
    elif primary_stressor == "mock_trend":
        advice_list.append("👉 **Treat Mocks as Diagnostics**: A lower mock score is not a reflection of your final score; it's a map highlighting exactly what to review. Analyze the mistakes, fix them, and move on.")

    # General coaching tips based on category
    if score > 60:
        advice_list.append("👉 **Reduce study block lengths**: Switch to 25-minute Pomodoros to prevent mental exhaustion.")
        advice_list.append("👉 **Light movement**: Take a 10-minute walk outside without your phone. Sunlight and movement lower cortisol.")
    else:
        advice_list.append("👉 **Active recall**: Instead of passively re-reading notes, close your eyes and explain the concept aloud. It is 3x more effective.")

    advice_text = "\n".join(advice_list)

    # 4. Final encouraging signoff
    if score <= 30.0:
        signoff = "You've got this! Keep cruising steadily, stay hydrated, and walk into that exam room with confidence."
    elif score <= 60.0:
        signoff = "You are in the zone. Channel this energy productively. You have done the work, now trust the process."
    elif score <= 80.0:
        signoff = "Take it one step at a time. Do not let the panic make decisions for you. Adjust the workload, sleep tonight, and let's get back on track tomorrow."
    else:
        signoff = "Your health is worth more than any score. Close the books for the next 3 hours. Take a shower, sleep, and let your brain reset. We will take a gentle approach tomorrow."

    full_response = f"""
*{quote}*

{intro}

### 🔍 Coach Diagnosis:
{stress_desc}

### 🛠 Coach's Action Plan:
{advice_text}

---
**💡 Final Word:** {signoff}
"""
    return full_response.strip()

def query_gemini_api(api_key, prompt_content):
    """Queries Gemini API with the student stress context."""
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={api_key}"
    headers = {"Content-Type": "application/json"}
    
    payload = {
        "contents": [{
            "parts": [{
                "text": prompt_content
            }]
        }],
        "generationConfig": {
            "temperature": 0.7,
            "maxOutputTokens": 800
        }
    }
    
    try:
        req = urllib.request.Request(
            url, 
            data=json.dumps(payload).encode('utf-8'),
            headers=headers,
            method="POST"
        )
        with urllib.request.urlopen(req, timeout=8) as response:
            res_data = json.loads(response.read().decode('utf-8'))
            return res_data["candidates"][0]["content"]["parts"][0]["text"]
    except Exception as e:
        raise RuntimeError(f"Gemini API Error: {str(e)}")

def query_openai_api(api_key, prompt_content):
    """Queries OpenAI API with the student stress context."""
    url = "https://api.openai.com/v1/chat/completions"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }
    
    payload = {
        "model": "gpt-4o-mini",
        "messages": [
            {
                "role": "system",
                "content": "You are a warm, highly encouraging, and professional Exam Stress & Study Recovery Coach. Your tone is supportive, practical, and scientific (not clinical or robotic). Speak directly to the student."
            },
            {
                "role": "user",
                "content": prompt_content
            }
        ],
        "temperature": 0.7,
        "max_tokens": 800
    }
    
    try:
        req = urllib.request.Request(
            url, 
            data=json.dumps(payload).encode('utf-8'),
            headers=headers,
            method="POST"
        )
        with urllib.request.urlopen(req, timeout=8) as response:
            res_data = json.loads(response.read().decode('utf-8'))
            return res_data["choices"][0]["message"]["content"]
    except Exception as e:
        raise RuntimeError(f"OpenAI API Error: {str(e)}")

def get_coach_insight(score, category_info, components, api_provider=None, api_key=None, custom_notes=""):
    """
    Orchestrates retrieving coach advice. Falls back to local hybrid engine if APIs fail or are absent.
    """
    # Create the prompt content for cloud APIs
    components_str = "\n".join([f"- {info['label']}: Contribution {info['contribution']}/30 (Value: {info['input']})" for k, info in components.items()])
    
    prompt = f"""
You are an expert Exam Stress Coach. Diagnose and guide a student based on these stress assessment metrics:
- Stress Score: {score}/100
- Stress Category: {category_info['category']} ({category_info['range']})
- Category Profile: {category_info['desc']}

Breakdown of stressors:
{components_str}

Student additional notes: "{custom_notes if custom_notes else 'None provided'}"

Provide:
1. A warm, motivational quote.
2. A supportive diagnostic breakdown pointing out the main stress drivers.
3. 3-4 actionable study strategy or wellness tips tailored to their stress state.
4. An encouraging sign-off message.

Make the response structured, clear, and highly engaging using markdown format.
"""
    
    if api_provider and api_key:
        try:
            if api_provider == "Gemini":
                return query_gemini_api(api_key, prompt)
            elif api_provider == "OpenAI":
                return query_openai_api(api_key, prompt)
        except Exception as e:
            # Return local advice with a warning header
            local_advice = generate_local_coach_response(score, category_info, components)
            return f"⚠️ *Note: API connection failed ({str(e)}). Falling back to Offline Coach Engine.* \n\n{local_advice}"
            
    # Default offline engine
    return generate_local_coach_response(score, category_info, components)
