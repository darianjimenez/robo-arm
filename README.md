# Welcome to our CompRobo Final Project Website!
Team Members: Rohan, Ahan, Ishan, Darian

For our final project, we designed an NLP-based robotic block picker solution that listens to user speech for a specific color, searches for a block of that color in its field of view, and moves to grip and pick up the block. For our robotic arm, we control a Hiwonder Arm and leverage its onboard camera, and we detect user speech using Wispr Flow. We utilize OpenCV to find blocks of a specified color and leverage a homography matrix to estimate the position of a block in the world frame. Finally, we incorporate inverse kinematics using the FunRobo Kinematics repo to move the robotic arm to its end effector pose. 

## Here is our Website for More Information:
https://sites.google.com/view/comprobo/

## Running
This code is made to run on a HiWonder 5-DOF Mobile Manipulator through SSH. The code in `laptop` runs on a computer with a microphone and the code in `robot` runs on the HiWonder robot. 

To run, clone this repo onto both the laptop and the HiWonder RasPi
Gain SSH access into the robot by running `ssh pi@ipaddress`

From inside `robo-arm` on your laptop, run:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install openai-whisper sounddevice
```

To set up the robot, follow the instructions on the [funrobo hiwonder repository](https://github.com/OlinCollege-FunRobo/funrobo_hiwonder)

Once you run `conda activate funrobo_hw` on the RasPi, you can run the following command to install necessary libraries on the robot:

```bash
pip install numpy opencv-python
```

Now on your laptop from inside `robo-arm` run:

```bash
cd laptop
python main.py
```

Now you can give the robot commands!
