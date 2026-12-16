import pytest
from robot.kinematics import forward_kinematics, inverse_kinematics

def test_forward_kinematics_vertical():
    """Test the arm pointing straight up"""
    joints = [0, 0, -5, 0, 0]
    result = forward_kinematics(joints)
    expected = (0, 0, 48.3, -90)
    assert result == pytest.approx(expected, abs=0.01)

def test_forward_kinematics_horizontal():
    """Test the arm extending horizontally to the left"""
    joints = [90, -90, -5, 0, 0]
    result = forward_kinematics(joints)
    expected = (0, 35.4, 12.9, 0)
    assert result == pytest.approx(expected, abs=0.01)

def test_inverse_kinematics_center():
    """Test reaching directly in front of the robot"""
    # Block position
    forward = 15
    left = 0
    height = 1
    # Calculate joint angles
    joints, pitch = inverse_kinematics(forward, left, height)
    assert joints is not None
    # Calculate position 
    x, y, z, angle = forward_kinematics(joints)
    assert x == pytest.approx(forward, abs=0.01)
    assert y == pytest.approx(left, abs=0.01)
    assert z == pytest.approx(height, abs=0.01)

def test_inverse_kinematics_left():
    """Test reaching a block to the left of the robot"""
    # Block position
    forward = 20
    left = 10
    height = 1
    # Calculate joint angles
    joints, pitch = inverse_kinematics(forward, left, height)
    assert joints is not None
    # Calculate position using the resulting joint angles
    x, y, z, angle = forward_kinematics(joints)
    assert x == pytest.approx(forward, abs=0.01)
    assert y == pytest.approx(left, abs=0.01)
    assert z == pytest.approx(height, abs=0.01)
