from utils import calculate_angle


class SquatCounter:
    def __init__(self, down_threshold=90, up_threshold=160):
        self.count = 0
        self.direction = 0
        self.down_threshold = down_threshold
        self.up_threshold = up_threshold

    def update(self, landmarks):
        if len(landmarks) < 29:
            return self.count, None, "No pose detected"

        hip = landmarks[24]
        knee = landmarks[26]
        ankle = landmarks[28]
        angle = calculate_angle(hip, knee, ankle)

        feedback = ""
        if angle < self.down_threshold and self.direction == 0:
            self.direction = 1
            feedback = "Going Down"
        elif angle > self.up_threshold and self.direction == 1:
            self.count += 1
            self.direction = 0
            feedback = "Good Squat!"
        else:
            if angle < self.down_threshold:
                feedback = "Too Deep"
            elif angle > self.up_threshold:
                feedback = "Stand Tall"
            else:
                feedback = "Hold Form"

        return self.count, angle, feedback


class PushUpCounter:
    def __init__(self, down_threshold=90, up_threshold=160):
        self.count = 0
        self.direction = 0
        self.down_threshold = down_threshold
        self.up_threshold = up_threshold

    def update(self, landmarks):
        if len(landmarks) < 15:
            return self.count, None, "No pose detected"

        shoulder = landmarks[12]  # Right shoulder
        elbow = landmarks[14]
        wrist = landmarks[16]
        angle = calculate_angle(shoulder, elbow, wrist)

        feedback = ""
        if angle < self.down_threshold and self.direction == 0:
            self.direction = 1
            feedback = "Push Down"
        elif angle > self.up_threshold and self.direction == 1:
            self.count += 1
            self.direction = 0
            feedback = "Push-Up Complete!"
        else:
            feedback = "Keep Elbows Controlled"

        return self.count, angle, feedback


class ShoulderPressCounter:
    def __init__(self, raise_threshold=160, lower_threshold=90):
        self.count = 0
        self.direction = 0
        self.raise_threshold = raise_threshold
        self.lower_threshold = lower_threshold

    def update(self, landmarks):
        if len(landmarks) < 13:
            return self.count, None, "No pose detected"

        hip = landmarks[24]
        shoulder = landmarks[12]
        elbow = landmarks[14]

        angle = calculate_angle(hip, shoulder, elbow)
        feedback = ""

        if angle > self.raise_threshold and self.direction == 0:
            self.direction = 1
            feedback = "Arms Up"
        elif angle < self.lower_threshold and self.direction == 1:
            self.count += 1
            self.direction = 0
            feedback = "Press Complete"
        else:
            feedback = "Controlled Movement"

        return self.count, angle, feedback


class JumpingJackCounter:
    def __init__(self):
        self.count = 0
        self.direction = 0

    def update(self, landmarks):
        if len(landmarks) < 17:
            return self.count, None, "No pose detected"

        # Use hand to hip distance
        wrist = landmarks[16]  # Right wrist
        ankle = landmarks[28]

        distance = ((wrist[1] - ankle[1]) ** 2 + (wrist[0] - ankle[0]) ** 2) ** 0.5
        feedback = ""

        if distance < 150 and self.direction == 0:
            self.direction = 1
            feedback = "Jump In"
        elif distance > 300 and self.direction == 1:
            self.count += 1
            self.direction = 0
            feedback = "Jump Out Complete"
        else:
            feedback = "Move Arms and Legs"

        return self.count, int(distance), feedback


# Factory method to select exercise

def get_exercise_counter(exercise_name):
    if exercise_name == "Squat":
        return SquatCounter()
    elif exercise_name == "Push-Up":
        return PushUpCounter()
    elif exercise_name == "Shoulder Press":
        return ShoulderPressCounter()
    elif exercise_name == "Jumping Jack":
        return JumpingJackCounter()
    else:
        return SquatCounter()
