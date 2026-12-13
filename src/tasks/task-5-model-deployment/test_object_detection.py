import unittest
from unittest.mock import mock_open, patch

import numpy as np

from object_detection import detect_object


class DetectionOverlayTests(unittest.TestCase):
    @patch("builtins.open", mock_open(read_data="crater\n"))
    @patch("object_detection.cv2.dnn_DetectionModel")
    def test_green_box_on_dark_grayscale_image(self, model):
        detect = model.return_value.detect
        detect.return_value = (np.array([0]), np.array([0.9]), [(40, 50, 60, 70)])

        image, labels, _ = detect_object(np.zeros((256, 256), dtype=np.uint8))

        self.assertEqual(detect.call_args[0][0].shape, (256, 256))
        self.assertEqual(labels, ["crater: 0.90"])
        np.testing.assert_array_equal(image[90, 40], [0, 255, 0])
        np.testing.assert_array_equal(image[90, 70], [0, 0, 0])

    @patch("builtins.open", mock_open(read_data="crater\n"))
    @patch("object_detection.cv2.dnn_DetectionModel")
    def test_no_detections_preserves_grayscale(self, model):
        model.return_value.detect.return_value = ((), (), ())
        frame = np.full((256, 256), 42, dtype=np.uint8)

        image, labels, scores = detect_object(frame)

        np.testing.assert_array_equal(image, frame)
        self.assertEqual((labels, scores), ([], []))
