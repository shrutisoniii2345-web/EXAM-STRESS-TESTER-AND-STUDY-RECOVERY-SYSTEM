def calculate_urgency_factor(days_left):
    """
    Calculates the exam urgency factor based on days remaining.
    - Close exams (<= 2 days) have maximum weight (100)
    - Distant exams (> 60 days) have minimal weight (10)
    """
    if days_left <= 2:
        return 100.0
    elif days_left <= 7:
        return 90.0
    elif days_left <= 14:
        return 75.0
    elif days_left <= 30:
        return 50.0
    elif days_left <= 60:
        return 25.0
    else:
        return 10.0

def calculate_stress_score(syllabus_completion, days_left, sleep_quality, anxiety_level, mock_trend):
    """
    Calculates raw and weighted components of the stress score and returns them.
    Formula:
    stress_score = (
        (100 - syllabus_completion) * 0.3 +
        exam_urgency_factor * 0.2 +
        (100 - sleep_quality) * 0.2 +
        anxiety_level * 0.2 +
        mock_test_trend_factor * 0.1
    )
    """
    # 1. Syllabus Factor (0 - 30 points)
    syllabus_gap = 100.0 - float(syllabus_completion)
    syllabus_contrib = syllabus_gap * 0.3
    
    # 2. Exam Urgency Factor (0 - 20 points)
    urgency_val = calculate_urgency_factor(int(days_left))
    urgency_contrib = urgency_val * 0.2
    
    # 3. Sleep Factor (0 - 20 points)
    sleep_gap = 100.0 - float(sleep_quality)
    sleep_contrib = sleep_gap * 0.2
    
    # 4. Anxiety Factor (0 - 20 points)
    anxiety_contrib = float(anxiety_level) * 0.2
    
    # 5. Mock Test Trend Factor (0 - 8 points)
    trend_map = {
        "improving": 20.0,
        "stable": 50.0,
        "declining": 80.0
    }
    trend_val = trend_map.get(mock_trend.lower(), 50.0)
    trend_contrib = trend_val * 0.1
    
    # Sum components
    raw_score = syllabus_contrib + urgency_contrib + sleep_contrib + anxiety_contrib + trend_contrib
    final_score = max(0.0, min(100.0, raw_score))
    
    # Return both final score and components breakdown for visual transparency
    return {
        "final_score": round(final_score, 1),
        "components": {
            "syllabus_completion": {
                "input": syllabus_completion,
                "contribution": round(syllabus_contrib, 1),
                "max": 30.0,
                "label": "Syllabus Deficit (30%)"
            },
            "exam_urgency": {
                "input": days_left,
                "contribution": round(urgency_contrib, 1),
                "max": 20.0,
                "label": "Exam Proximity (20%)"
            },
            "sleep_deprivation": {
                "input": sleep_quality,
                "contribution": round(sleep_contrib, 1),
                "max": 20.0,
                "label": "Sleep Deficit (20%)"
            },
            "anxiety": {
                "input": anxiety_level,
                "contribution": round(anxiety_contrib, 1),
                "max": 20.0,
                "label": "Self-rated Anxiety (20%)"
            },
            "mock_trend": {
                "input": mock_trend,
                "contribution": round(trend_contrib, 1),
                "max": 8.0,
                "label": "Mock Test Trend (10%)"
            }
        }
    }

def get_stress_category(score):
    """Categorizes stress score into boundaries."""
    if score <= 30.0:
        return {
            "category": "Low Stress",
            "range": "0–30",
            "class": "low",
            "color": "#10b981", # Green
            "badge_class": "badge-low",
            "desc": "Healthy preparation state. You are likely feeling prepared, composed, and well-rested. Keep maintaining this balance."
        }
    elif score <= 60.0:
        return {
            "category": "Balanced Stress",
            "range": "31–60",
            "class": "balanced",
            "color": "#3b82f6", # Blue/Yellow
            "badge_class": "badge-balanced",
            "desc": "Optimal arousal level. This is the 'positive stress' (eustress) region that keeps you alert, motivated, and productive without overwhelming you."
        }
    elif score <= 80.0:
        return {
            "category": "High Stress",
            "range": "61–80",
            "class": "high",
            "color": "#f59e0b", # Orange
            "badge_class": "badge-high",
            "desc": "Warning zone. Elevated stress is beginning to hamper cognitive performance, memory retention, or sleep. Intervention is recommended."
        }
    else:
        return {
            "category": "Burnout Risk",
            "range": "81–100",
            "class": "burnout",
            "color": "#ef4444", # Red
            "badge_class": "badge-burnout",
            "desc": "Critical zone. Extreme pressure combined with insufficient recovery. Urgent load reduction, restorative sleep, and mental breaks are needed to prevent collapse."
        }

def get_stress_driver_explanation(components):
    """Generates text explanations of the primary drivers of stress."""
    sorted_components = sorted(
        components.items(), 
        key=lambda item: item[1]["contribution"], 
        reverse=True
    )
    
    explanations = []
    for key, info in sorted_components:
        contrib = info["contribution"]
        val = info["input"]
        label = info["label"]
        pct_of_max = (contrib / info["max"]) * 100.0
        
        if pct_of_max >= 70.0:
            if key == "syllabus_completion":
                explanations.append(f"🔴 **Syllabus completion is low ({val}%)**: This is causing substantial preparation anxiety. You have {100-val}% left to cover.")
            elif key == "exam_urgency":
                explanations.append(f"🔴 **Time is short ({val} days remaining)**: The looming exam date triggers high time pressure.")
            elif key == "sleep_deprivation":
                explanations.append(f"🔴 **Poor sleep quality ({val}/100)**: Cognitive fatigue is compounding your mental load. Brain recovery is impaired.")
            elif key == "anxiety":
                explanations.append(f"🔴 **High self-rated anxiety ({val}/100)**: Intrusive thoughts or physiological stress are inflating your worry levels.")
            elif key == "mock_trend":
                explanations.append(f"🔴 **Declining mock test trend**: Drop in scores is fueling self-doubt and performance pressure.")
        elif pct_of_max >= 40.0:
            if key == "syllabus_completion":
                explanations.append(f"🟡 **Moderate syllabus gaps ({val}% finished)**: Still requires focused planning, but you've built a solid base.")
            elif key == "exam_urgency":
                explanations.append(f"🟡 **Exam date is approaching ({val} days)**: Time pressure is moderate. Stay steady.")
            elif key == "sleep_deprivation":
                explanations.append(f"🟡 **Suboptimal sleep ({val}/100)**: Rest could be improved to enhance retention and focus.")
            elif key == "anxiety":
                explanations.append(f"🟡 **Moderate anxiety ({val}/100)**: Typical exam tension. Manageable with basic relaxation.")
            elif key == "mock_trend":
                explanations.append(f"🟡 **Stable mock test performance**: Your scores are holding steady. Work on incremental adjustments.")
        else:
            if key == "syllabus_completion":
                explanations.append(f"🟢 **Excellent syllabus coverage ({val}%)**: You have completed the bulk of the material.")
            elif key == "exam_urgency":
                explanations.append(f"🟢 **Comfortable timeframe ({val} days left)**: You have sufficient runway to review methodically.")
            elif key == "sleep_deprivation":
                explanations.append(f"🟢 **Good sleep hygiene ({val}/100)**: Your body and mind are receiving quality rest.")
            elif key == "anxiety":
                explanations.append(f"🟢 **Low subjective anxiety ({val}/100)**: You feel calm and focused.")
            elif key == "mock_trend":
                explanations.append(f"🟢 **Improving mock performance**: Your trend is upward, reinforcing your confidence.")
                
    return explanations

def get_detailed_stress_factors(components):
    """
    Generates detailed analysis cards for each stress factor, including
    impact, status, explanation, and actionable counter-strategies.
    """
    detailed_factors = {}
    for key, info in components.items():
        contrib = info["contribution"]
        val = info["input"]
        max_val = info["max"]
        pct = (contrib / max_val) * 100.0 if max_val > 0 else 0
        
        if pct >= 70.0:
            status = "Critical"
            status_color = "#ef4444"
            status_class = "danger"
            badge = "🔴 Critical"
        elif pct >= 40.0:
            status = "Moderate"
            status_color = "#f59e0b"
            status_class = "warning"
            badge = "🟡 Moderate"
        else:
            status = "Optimal"
            status_color = "#10b981"
            status_class = "success"
            badge = "🟢 Optimal"
            
        if key == "syllabus_completion":
            title = "Syllabus Progress Deficit"
            curr_str = f"{100-val}% remaining" if val < 100 else "Completed!"
            explanation = "Unfinished syllabus topics create a constant cognitive background threat. The brain feels unprepared, which disrupts focused study and causes persistent anxiety."
            tip = "Apply the 80/20 Pareto principle. Identify the top 3 highest-weight chapters from past exams. Focus on mastering those; stop opening new topics."
        elif key == "exam_urgency":
            title = "Time Proximity Pressure"
            curr_str = f"{val} days left"
            explanation = "As the exam date nears, time pressure triggers a fight-or-flight response. This narrows your cognitive focus and can cause planning paralysis."
            tip = "Break the remaining time into micro-sessions (e.g. morning/afternoon blocks). Focus solely on the active session. Hide all countdown apps."
        elif key == "sleep_deprivation":
            title = "Sleep Deprivation & Fatigue"
            curr_str = f"Quality: {val}/100"
            explanation = "Sleep is critical for memory consolidation. Sleeping poorly spikes cortisol, impairs logic processing, and lowers your emotional resistance to stress."
            tip = "Set a strict cutoff time for study at least 90 minutes before bed. Keep screens out of your bedroom, and aim for a consistent 7-8 hours of sleep."
        elif key == "anxiety":
            title = "Subjective Worry & Tension"
            curr_str = f"Level: {val}/100"
            explanation = "High self-rated anxiety indicates performance pressure, negative self-talk, or physical stress (muscle tension, shallow breathing)."
            tip = "Practice box breathing in the Calm Down tab to downregulate your nervous system. Write down your worries for 5 minutes to empty your mind."
        elif key == "mock_trend":
            title = "Mock Performance Trend"
            curr_str = f"Trend: {val}"
            explanation = "A stable or declining mock exam trend triggers self-doubt and fear of failure. It feels like your efforts aren't producing results."
            tip = "Treat mocks strictly as diagnostic tools, not predictions. Catalog errors as 'silly errors' vs 'lack of knowledge' and address silly errors first."
            
        detailed_factors[key] = {
            "title": title,
            "current_value": curr_str,
            "contribution": contrib,
            "max": max_val,
            "pct": round(pct, 1),
            "status": status,
            "status_color": status_color,
            "status_class": status_class,
            "badge": badge,
            "explanation": explanation,
            "tip": tip
        }
    return detailed_factors

def generate_recovery_plan(score, category_info, components):
    """
    Generates dynamic study recovery recommendations based on stress level and drivers.
    """
    category = category_info["category"]
    
    # 1. Determine recommended study hours based on stress
    if category == "Low Stress":
        rec_study_hours = 6.0
        active_techniques = [
            "**Full Practice Exams**: Since stress is low, test yourself under strict exam conditions to lock in exam pacing.",
            "**Deep Focus Blocks**: Execute 2-hour uninterrupted sessions to cover advanced concepts."
        ]
        break_rec = "Use the standard **50-10 Pomodoro** system (50 mins study, 10 mins active movement break)."
        relaxation = "Brief morning visualization of exam day success and light daily stretching."
        focus_tech = "Active Recall flashcards and Feynman explanations to peers."
        warnings = [
            "Avoid becoming complacent; maintain your structured routines.",
            "Don't change your sleep schedule even if you feel completely fine."
        ]
    elif category == "Balanced Stress":
        rec_study_hours = 7.0
        active_techniques = [
            "**Spaced Repetition Review**: Review high-yield notes at increasing intervals to maintain memory consolidation.",
            "**Active Recall Quizzes**: Mix active self-testing with brief summaries."
        ]
        break_rec = "Implement the **Pomodoro technique** (25 mins study, 5 mins walk/stretch). Take a longer 20-min break after 4 cycles."
        relaxation = "10 minutes of guided mindfulness or deep box breathing in the afternoon."
        focus_tech = "Minimize distractions by blocklist web extensions. Listen to Binaural Beats (8-12Hz Alpha waves) for flow state."
        warnings = [
            "Do not skip meals or exercise blocks to 'squeeze in' extra study time.",
            "Limit coffee/energy drinks after 2:00 PM to protect sleep quality."
        ]
    elif category == "High Stress":
        rec_study_hours = 5.0  # Reducing hours to curb fatigue
        active_techniques = [
            "**High-Weight Subject Triage**: Focus exclusively on chapters that carry the most marks. Deprioritize niche or complex new topics.",
            "**Open-book summaries**: Read summary guides to build confidence without the pressure of closed-book testing."
        ]
        break_rec = "Employ the **Ultradian Rhythm method**: Study for 45 minutes, followed by a mandatory 15-minute complete mental disconnect."
        relaxation = "Box Breathing (4-4-4-4 technique) twice daily, or Progressive Muscle Relaxation (PMR) before bed."
        focus_tech = "Study in a tidy, distraction-free room. Use written check-lists of tiny, bite-sized tasks to build momentum."
        warnings = [
            "Stop studying at least 1.5 hours before sleeping. Avoid screen blue-light.",
            "Do not start studying entirely new textbooks or references at this late stage.",
            "Avoid discussing preparation status with anxious peers; it amplifies comparison anxiety."
        ]
    else:  # Burnout Risk
        rec_study_hours = 3.0  # Drastic reduction for recovery
        active_techniques = [
            "**Minimal Passive Review**: Browse through formula sheets or mind maps. Avoid heavy memorization or mock testing.",
            "**Verbal explanations**: Verbally outline core ideas to a family member or aloud to self, keeping cognitive load light."
        ]
        break_rec = "Use the **25-10 soft flow**: Study 25 minutes, rest 10 minutes. Limit to maximum 3 blocks before a 2-hour long restorative gap."
        relaxation = "Deep breathing exercises (try the Calm Down breathing bubble), quiet nature walks, and 8+ hours of sleep. Screen fast."
        focus_tech = "Work on one single task at a time. Play white noise or soft rain soundscapes to soothe nervous system hyperarousal."
        warnings = [
            "**ABSOLUTELY NO All-Nighters**: Sleeping less than 6 hours will drastically lower your retrieval ability.",
            "Avoid screens during breaks—rest your eyes and brain completely.",
            "Refrain from self-criticism. Right now, physical and mental recovery is your highest yield study activity."
        ]

    # Adjust recommendations based on specific drivers:
    # If sleep is the main driver of stress
    if components["sleep_deprivation"]["contribution"] >= 14.0:
        relaxation += " Add a 20-minute power nap before 3:00 PM. Drink chamomile tea before bed."
        warnings.append("Do not consume caffeine or heavy snacks within 6 hours of bedtime.")
        
    # If syllabus is a heavy driver of stress
    if components["syllabus_completion"]["contribution"] >= 20.0:
        active_techniques.insert(0, "✨ **Pareto Principle (80/20 Rule)**: 80% of exam marks often come from 20% of the syllabus. Identify past exam trends and prioritize those core topics.")
        
    return {
        "recommended_hours": rec_study_hours,
        "active_techniques": active_techniques,
        "break_recommendation": break_rec,
        "relaxation_suggestion": relaxation,
        "focus_improvement": focus_tech,
        "what_not_to_do": warnings
    }

def adjust_study_scheduler(subjects, total_days, stress_score):
    """
    Automatically allocates study blocks and balances rest days based on subjects and stress level.
    If stress score is high, it inserts mandatory 'rest modules' and scales down workload.
    """
    adjusted_plan = []
    
    # Scaling factor based on stress (high stress -> fewer study blocks, more recovery)
    if stress_score <= 30.0:
        study_intensity = 1.0
        rest_blocks = 1
    elif stress_score <= 60.0:
        study_intensity = 0.9
        rest_blocks = 2
    elif stress_score <= 80.0:
        study_intensity = 0.75
        rest_blocks = 3
    else:
        study_intensity = 0.5
        rest_blocks = 4
        
    # Calculate days available for study vs rest
    total_rest_days = min(int(total_days * 0.2) + rest_blocks, int(total_days * 0.5))
    total_rest_days = max(1, total_rest_days)
    study_days = max(1, total_days - total_rest_days)
    
    # Distribute subjects across study days
    if not subjects:
        subjects = ["General Revision"]
        
    sub_count = len(subjects)
    days_per_sub = max(1.0, study_days / sub_count)
    
    for i, sub in enumerate(subjects):
        days_allocated = round(days_per_sub, 1)
        # Daily study duration adjusted for stress
        daily_hours = round(8.0 * study_intensity, 1)
        
        adjusted_plan.append({
            "subject": sub,
            "days_allocated": days_allocated,
            "daily_hours": daily_hours,
            "focus_type": "Deep Review" if stress_score < 60 else "Triage & Core Concepts",
            "weekly_rest_days": round(total_rest_days / max(1, (total_days/7)), 1)
        })
        
    return {
        "study_days": study_days,
        "rest_days": total_rest_days,
        "intensity_percentage": int(study_intensity * 100),
        "schedule": adjusted_plan
    }
