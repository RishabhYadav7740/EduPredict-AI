def engagement(frame):
    return frame.assign(Study_Attendance=frame.Hours_Studied * frame.Attendance / 100)

