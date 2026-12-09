# Weclome to our CompRobo Final Project Website!
Team Members: Rohan, Ahan, Ishan, Darian

## Milestone 2 Update:
For this milestone, we've made significant progress towards our MVP. We have integrated the individual components and can now move the arm towards a red block with a simple command. 

**Status of computational set-up / hardware set-up:**
* Last milestone we were able to interface with the hiwonder and move it using the controller and experimented with the reverse kinematics already implemented. 
* Since then, we have been able to use the hiwonders onboard camera and have a communication system between the RasPi on the robot and a laptop. We've done this because the depth estimation model we're using (depth anything), is very computationally intensive and struggles to run on the RasPi. We run our CV algorithms on the laptop while the RasPi handles camera capture and arm movement. 

### Major components of the project and their status:
**Block Detection:**
* For this part of the project we experimented with Depth Anything 3 to determine the 3D position of the blocks relative to where the camera is. We struggled to get this working due to it incorrectly estimating distances.
* To get around this, we used a homography transform with reference points on the table (taken from a specific camera starting point) which much more accurately allows us to translate the pixel coordinates into physical coordinates. 

**Image of Progress:**

![alt text](color2.jpeg)

**Python Libraries:** opencv, numpy, depth anything 3

**Speech to Text and NLP:**
Current Status: This has largely stayed the same. We were able to get it working for our first milestone and now simply acts as a trigger to activate the robot. 
**Python Libraries:** whisper, sounddevice

**Arm Movement:**
* Since our last milestone, we've implemented our own forward and inverse kinematics using measured distances from the arm. 
* We have also implemented a fixed sequence the robot uses to grasp a (red) block in front of it. 
**Python Libraries:** math, time

**Limitations and Potential Next Steps:**
Although we are very much on track for our final demo, we still face some issues with interfacing with hardware (inconsistencies with servos, measurements, etc.)
* As anticipated, traslating the pixel coordinates into actual physical coordinates we can use has been fairly challenging. It may be worthwhile to consult the other team using the hiwonder to learn more about their solution
* We also don't have a check in place to make sure the robot actually grabbed the block, so it could miss entirely and we wouldn't know.
* We haven't tested the other colors yet and may have to pivot how we detect color based on that.

## Progress Towards MVP
The goals for the MVP are on track and we anticipate having a working MVP robot by demo day. Our goal was to move a robot arm using natural language processing to pick up either a red, blue, or green block. 

### Milestone 2 Video:
https://drive.google.com/file/d/1bEkanfhY9uZnW9-UZ40nSu4VO7xBYcvg/view?usp=sharing 





## Milestone 1 Update: 
So far, work for our MVP is on track, and we’re beginning research on our stretch goals.

### Status of computational set-up / hardware set-up:
* So far we have been able to connect to the HiWonders arm and use the controller to pick objects up using the instructions provided by the FunRobo repo. We have also been able to set coordinates for the robot arm to go to using the provided code. 

### Major components of the project and their status:
**Color identification:** 
* This file can detect cube shaped objects in front of it (provided a clear working area), identify the color of each cube, and output a set of coordinates the robot arm can use to pick up the cube.
* Current Status: We have a working script which can detect red, green, and blue squares, draw a border around them, and give the center point of each block (we can then use those coordinates with the robot arm so it knows where to go). It currently works with our laptops webcams and requires a blank background.
* Python Libraries: opencv, numpy

**Speech to Text and NLP:**
* The plan for this is to have a file which takes in speech live, infers which color cube the user wants to move with natural language processing, and communicates which block to move.
* Current Status: We have a working script which is able to take live user speech and output the correct block color the user has requested to be picked up. 
* Python Libraries: whisper, sounddevice

**Arm Movement:**
* For this aspect of the project, we want to be able to give the arm coordinates to move to based on where each of the blocks are.
* Current Status: Currently we are able to move the arm to a given set of coordinates, but we have not yet been able to use it to pick anything up. Movement is limited to what we have described in the hardware setup section.

**Testing and Integration:**
* Current Status: So far we have not been able to integrate these components on the robot itself due to time limitations and many team members getting sick/traveling.
* Next Steps: We plan to have an integrated system by the next check-in, which is able to at least go to a cube of a given color based on the users speech. We are also currently conducting research on better pipelines for STT and potentially using more colors than just RGB.

### Potential risks to reaching the MVP:
* So far the main risks are interfacing with the hardware. We’ve run into some issues where one day the robot is working completely fine but the next day it’s not
* We were correct in our assumption that the robot would take some time to get set up 
* The best way we see to combat this is to keep our environment clean and report to each other when any change has been made on the robot
* We’ve also run into issues with the natural language processing often being incorrect (or detecting another language) if we don’t speak to it very clearly
* For the Computer Vision aspect of the project, we haven’t run into many issues, however, we don’t anticipate too many for our MVP given we are only using red, green, and blue blocks

### Goals for Milestone 2:
* For Milestone 2 we are on track for what we initially hoped to have done for our MVP. We plan to take these individual parts and incorporate them together. We want to have our robot be able to detect where the blocks are and go to certain blocks given a voice command. We simply want to confirm all the modules can work together, so we will test that the robot can use its own camera and move to a single block using a voice trigger.

## Installation

Clone [funrobo_hiwonder](https://github.com/OlinCollege-FunRobo/funrobo_hiwonder) and [funrobo_kinematics](https://github.com/OlinCollege-FunRobo/funrobo_kinematics) into the same parent directory as `robo-arm`.

From inside `robo-arm`, run:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```