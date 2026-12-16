import subprocess
from voice_command import listen_for_command

ROBOT = "pi@192.168.16.210"
ROBOT_PATH = "~/funrobo_ws/robo-arm/robot"
PYTHON_PATH = "/home/pi/miniforge3/envs/funrobo_hw/bin/python"

def main():
    while True:
        print("Listening...")
        color, position = listen_for_command()
        if color is None:
            continue
        print("Requested color: ", color)
        print("Requested position: ", position)

        command = f"cd {ROBOT_PATH} && {PYTHON_PATH} pick_block.py --color {color} --position {position}"
        subprocess.run(["ssh", ROBOT, command], check=True)


if __name__ == "__main__":
    main()
