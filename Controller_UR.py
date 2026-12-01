import math
import tkinter as tk
from tkinter import *
from controller import Robot

robot = Robot()
timestep = int(robot.getBasicTimeStep())



motor1 = robot.getDevice("joint1")
motor2 = robot.getDevice("joint2")
motor3 = robot.getDevice("joint3")
gripperR = robot.getDevice("gripper::right")

step_count = 0
target_pos = 0

while robot.step(timestep) != -1:

 

# ================
    val = scale.get()
    motor1.setPosition(val)
    # motor2.setPosition(target_pos1)
    # motor3.setPosition(target_pos1)
    step_count += 1

def lister_devices(robot):
    """liste  les devices du robot avec leur type."""
    print("=== Devices disponibles ===")
    for i in range(robot.getNumberOfDevices()):
        d = robot.getDeviceByIndex(i)
        print(f"  [{i:2d}] {d.getName():<30s} {type(d).__name__}")
    print("===========================")

print(lister_devices(robot))

