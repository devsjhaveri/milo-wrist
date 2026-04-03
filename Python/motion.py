DEADBAND = 0.1  # if offset is within this range, consider centered

def decide_command(x_offset, y_offset):
    # priority: fix the larger error first
    if abs(x_offset) > abs(y_offset):
        # yaw correction needed more urgently
        if x_offset < -DEADBAND:
            return 'a'  # eyes are left, yaw left
        elif x_offset > DEADBAND:
            return 'd'  # eyes are right, yaw right
    else:
        # pitch correction needed more urgently
        if y_offset < -DEADBAND:
            return 'w'  # eyes are above center, pitch up
        elif y_offset > DEADBAND:
            return 's'  # eyes are below center, pitch down
    
    return 'x'  # within deadband on both axes, stop