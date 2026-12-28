import unittest
from vision.gesture_smoothing import GestureStabilizer
class GestureStabilizerTests(unittest.TestCase):
    def test_requires_consensus(self):
        s=GestureStabilizer(5,4)
        for g in ["POINT","POINT","IDLE","POINT"]: s.update(g)
        self.assertEqual(s.update("POINT"),"POINT")
    def test_single_frame_noise_does_not_replace_stable_pose(self):
        s=GestureStabilizer(5,4)
        for g in ["FIST"]*5: s.update(g)
        self.assertEqual(s.update("PINCH"),"FIST")
if __name__ == "__main__": unittest.main()
