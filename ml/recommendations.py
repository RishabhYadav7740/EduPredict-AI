def suggestions(profile):
    items = [dict(category="Revision",text="Set aside one session to review errors from a prior assessment and retry similar questions.")]
    if profile["Attendance"] < 85:
        items.append(dict(category="Attendance",text="Identify an upcoming attendance barrier and ask for a catch-up plan or class notes."))
    if profile["Hours_Studied"] < 20:
        items.append(dict(category="Study habits",text="Schedule short, recurring study blocks and end each block with a retrieval exercise."))
    if profile["Sleep_Hours"] < 7:
        items.append(dict(category="Routine",text="Keep a consistent schedule and leave enough time for rest before the exam."))
    if profile["Tutoring_Sessions"] == 0:
        items.append(dict(category="Tutoring",text="Consider a teacher office hour or peer study session for your two hardest topics."))
    return items

def alternative(profile, features):
    caps = {item["key"]: item["training_max"] for item in features}
    updated = profile.copy()
    for key, change, goal in [("Attendance",10,95),("Hours_Studied",4,24),("Sleep_Hours",1,8),("Tutoring_Sessions",1,2)]:
        updated[key] = max(profile[key], min(profile[key]+change,goal,caps[key]))
    updated["Tutoring_Sessions"] = int(updated["Tutoring_Sessions"])
    return updated

