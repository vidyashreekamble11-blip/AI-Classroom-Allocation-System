import pandas as pd

classrooms = pd.read_csv("data/classrooms.csv")
regular = pd.read_csv("data/regular_timetable.csv")
exams = pd.read_csv("data/exam_schedule.csv")

combined = []

for _, row in regular.iterrows():
    combined.append({
        "day": row["day"],
        "time": row["time"],
        "class": row["class"],
        "subject": row["subject"],
        "students": row["students"],
        "type": "lecture",
        "preferred_room": row["preferred_room"]
    })

for _, row in exams.iterrows():
    combined.append({
        "day": row["day"],
        "time": row["time"],
        "class": "EXAM",
        "subject": row["subject"],
        "students": row["students"],
        "type": "exam",
        "preferred_room": None
    })

unique_slots = list(set((e["day"], e["time"]) for e in combined))

final_schedule = []

for day, time in unique_slots:

    slot_events = [e for e in combined if e["day"] == day and e["time"] == time]

    room_status = {room["room_id"]: "FREE" for _, room in classrooms.iterrows()}
    used_rooms = []

    slot_events.sort(key=lambda x: 0 if x["type"] == "exam" else 1)

    for event in slot_events:

        suitable_rooms = classrooms[
            classrooms["capacity"] >= event["students"]
        ]

        if event["type"] == "exam":
            suitable_rooms = suitable_rooms[suitable_rooms["type"] == "exam_hall"]

            for _, room in suitable_rooms.iterrows():
                if room["room_id"] not in used_rooms:
                    used_rooms.append(room["room_id"])
                    room_status[room["room_id"]] = f"EXAM: {event['subject']}"
                    break

        else:
            preferred = event["preferred_room"]
            allocated_room = None
            reallocated_from = None

            if preferred in room_status and preferred not in used_rooms:
                allocated_room = preferred
                used_rooms.append(preferred)
            else:
                for _, room in suitable_rooms.iterrows():
                    if room["room_id"] not in used_rooms:
                        allocated_room = room["room_id"]
                        used_rooms.append(allocated_room)
                        reallocated_from = preferred
                        break

            if allocated_room:
                if reallocated_from:
                    room_status[allocated_room] = (
                        f"{event['class']} - {event['subject']} "
                        f"(Reallocated from Room {reallocated_from} to {allocated_room})"
                    )
                else:
                    room_status[allocated_room] = (
                        f"{event['class']} - {event['subject']}"
                    )

    final_schedule.append({
        "day": day,
        "time": time,
        "rooms": room_status
    })

print("\n========== CLASSROOM ALLOCATION SYSTEM ==========\n")

day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]

final_schedule = sorted(
    final_schedule,
    key=lambda x: (day_order.index(x["day"]) if x["day"] in day_order else 99, x["time"])
)

for slot in final_schedule:

    print("\n=================================================")
    print(f"DAY: {slot['day']}  |  TIME: {slot['time']}")
    print("=================================================")

    for room_id in sorted(slot["rooms"].keys()):
        print(f"Room {room_id} → {slot['rooms'][room_id]}")

print("\n================ END OF SCHEDULE ================\n")
