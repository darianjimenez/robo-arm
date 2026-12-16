# Welcome to our CompRobo Final Project Website!
Team Members: Rohan, Ahan, Ishan, Darian

For our final project, we designed an NLP-based robotic block picker solution that listens to user speech for a specific color, searches for a block of that color in its field of view, and moves to grip and pick up the block. For our robotic arm, we control a Hiwonder Arm and leverage its onboard camera, and we detect user speech using Wispr Flow. We utilize OpenCV to find blocks of a specified color and leverage a homography matrix to estimate the position of a block in the world frame. Finally, we incorporate inverse kinematics using the FunRobo Kinematics repo to move the robotic arm to its end effector pose. 

## Here is our Website for More Information:
https://sites.google.com/view/comprobo/

## Installation
This code is all made to run on a HiWonder 5-DOF Mobile Manipulator

Clone [funrobo_hiwonder](https://github.com/OlinCollege-FunRobo/funrobo_hiwonder) and [funrobo_kinematics](https://github.com/OlinCollege-FunRobo/funrobo_kinematics) into the same parent directory as `robo-arm`.

From inside `robo-arm`, run:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```
