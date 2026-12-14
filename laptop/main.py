import subprocess
from voice_command import listen_for_color

ROBOT = "pi@matilda"
ROBOT_PATH = "~/funrobo_ws/robo-arm/robot"
PYTHON_PATH = "/home/pi/miniforge3/envs/funrobo_hw/bin/python"

def main():
    while True:
        print("Listening...")
        color = listen_for_color()
        if color is None:
            continue
        print("Requested color:", color)

        command = f"cd {ROBOT_PATH} && {PYTHON_PATH} pick_block.py --color {color}"
        subprocess.run(["ssh", ROBOT, command], check=True)


if __name__ == "__main__":
    main()
