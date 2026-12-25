from driver import Driver
from odometry import Odometry
from arm import Arm
import math
from absolute import read150Frames, get_categories
import arm

d = Driver()
o = Odometry()
arm = Arm()

categories = get_categories()

arm.set_base(0.6)
arm.set_arm(0.7)
arm.set_wrist(0.7)

flag = False

bins = {
    "sock": [-16, 0],
    "stationary": [-16, 0],
    "misc": [-16, 0]
}

objects = read150Frames()
targets = []
for i in objects:
    if (categories[i.cls] == "misc" or categories[i.cls] == "sock" or categories[i.cls] == "stationary") and i.y < 100:
        targets.append(i)

targets = sorted(targets, key=lambda o: o.y)

print(targets[0].x, targets[0].y, categories[targets[0].cls], len(targets))

state = "to object"

for obj in targets:
    obj_category = categories[obj.cls]
    movetox, movetoy = obj.y-4, obj.x
    print(f"now moving: {movetox}, {movetoy}")
    state = "to object"
    flag = False
    while True:
        
        # o.update(True)
        # x, heading = o.get_x(), o.get_heading()

        # if state == "to_object":
        #     if d.drive_forward(x, int(target_x)):
        #         arm.pickup()
        #         obj.picked_up = True
        #         target_x = bins[obj_category][0]
        #         state = "to_bin"

        # elif state == "to_bin":
        #     if d.drive_forward(x, int(target_x)):
        #         state = "turn_to_bin"

        # elif state == "turn_to_bin":
        #     if d.turn(heading, 90):
        #         arm.drop()
        #         state = "turn_back"

        # elif state == "turn_back":
        #     if d.turn(heading, 0):   # 0 == 360, original heading
        #         break
        o.update(True)
        x, y, heading = o.get_x(), o.get_y(), o.get_heading();

        if state == "to object":
            if d.drive_forward(x, int(movetox)):
                state = "pick up"

        if state == "pick up":
            print("here!!")
            arm.pickup()
            movetox, movetoy = bins[obj_category][0], bins[obj_category][1]
            flag = False
            obj.picked_up = True
            state = "to bin"
            
        if state == "to bin":
            if d.drive_forward(x, int(movetox)):
                state = "drop"

        if state == "drop":
            arm.drop()
            break;