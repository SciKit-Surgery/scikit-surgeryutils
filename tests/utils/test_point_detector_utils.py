"""Tests for creating point detectors from configuration."""
import cv2
import pytest
import sksurgeryutils.utils.point_detector_utils as pdu


def test_get_aruco_dictionary():
    assert pdu.get_aruco_dictionary("DICT_4X4_250") is not None
    assert pdu.get_aruco_dictionary(cv2.aruco.DICT_4X4_250) is not None
    with pytest.raises(ValueError):
        pdu.get_aruco_dictionary("DICT_NONSENSE")
    with pytest.raises(ValueError):
        pdu.get_aruco_dictionary("CALIB_CB_ADAPTIVE_THRESH")
    with pytest.raises(ValueError):
        pdu.get_aruco_dictionary(4.0)
    with pytest.raises(ValueError):
        pdu.get_aruco_dictionary(True)


def test_create_chessboard_detector_by_default():
    method, detector, minimum = pdu.create_point_detector({})
    assert method == pdu.CHESSBOARD
    assert detector is not None
    assert minimum == 140


def test_create_charuco_plus_chessboard_detector():
    method, detector, minimum = pdu.create_point_detector(
        {"method": "charuco_plus_chessboard", "minimum number of points": 40})
    assert method == pdu.CHARUCO_PLUS_CHESSBOARD
    assert minimum == 40
    ids, _, _ = detector.get_points(detector.get_reference_image())
    assert ids.shape[0] > 40


def test_unsupported_method():
    with pytest.raises(ValueError):
        pdu.create_point_detector({"method": "dots"})
