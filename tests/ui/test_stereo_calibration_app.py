"""Tests for stereo calibration app."""
import copy
import shutil
import pytest
from sksurgeryutils.ui.sksurgerystereocalibration_app import \
    run_stereo_calibration

config = {
    "method": "charuco_plus_chessboard",
    "dictionary": "DICT_4X4_250",
    "charuco squares": [19, 26],
    "charuco square size in mm": 5,
    "charuco marker size in mm": 4,
    "chessboard squares": [9, 14],
    "chessboard square size in mm": 3,
    "minimum number of points": 50,
    "minimum number of views": 5
}

LEFT_DIR = 'tests/data/charuco_plus_chessboard_stereo/left'
RIGHT_DIR = 'tests/data/charuco_plus_chessboard_stereo/right'


def test_stereo_calibration(tmp_path):
    """
    9 pairs, one has no visible pattern, so 8 are used.
    """
    proj_err, recon_err, params = run_stereo_calibration(
        config, LEFT_DIR, RIGHT_DIR,
        output_dir=str(tmp_path), file_prefix="stereo")

    assert proj_err < 2.0
    assert recon_err < 10.0
    # Baseline of DaVinci scope is about 5.5mm.
    assert 5.0 < abs(params.l2r_tvec[0][0]) < 6.0

    for name in ["stereo.left.intrinsics.txt",
                 "stereo.right.intrinsics.txt",
                 "stereo.l2r.txt",
                 "stereo.left.images.7.png"]:
        assert (tmp_path / name).is_file()
    assert not (tmp_path / "stereo.left.images.8.png").exists()


def test_stereo_calibration_no_save():
    """
    Without output dir or prefix, nothing is saved, results returned.
    """
    proj_err, _, _ = run_stereo_calibration(config, LEFT_DIR, RIGHT_DIR)
    assert proj_err < 2.0


def test_error_if_no_chessboard():
    """
    If the detector throws (no chessboard), that pair is skipped.
    """
    strict_config = copy.deepcopy(config)
    strict_config["error if no chessboard"] = True
    proj_err, _, _ = run_stereo_calibration(strict_config, LEFT_DIR, RIGHT_DIR)
    assert proj_err < 2.0


def test_too_few_views():
    """
    Should throw ValueError if not enough pairs have points detected.
    """
    greedy_config = copy.deepcopy(config)
    greedy_config["minimum number of views"] = 9
    with pytest.raises(ValueError):
        run_stereo_calibration(greedy_config, LEFT_DIR, RIGHT_DIR)


def test_no_config():
    """
    Should throw ValueError if no configuration.
    """
    with pytest.raises(ValueError):
        run_stereo_calibration(None, LEFT_DIR, RIGHT_DIR)


def test_invalid_method():
    """
    Should throw ValueError if method is not supported.
    """
    duff_config = copy.deepcopy(config)
    duff_config["method"] = "dots"
    with pytest.raises(ValueError):
        run_stereo_calibration(duff_config, LEFT_DIR, RIGHT_DIR)


def test_mismatched_folders(tmp_path):
    """
    Left and right folders must have the same number of images.
    """
    shutil.copy(RIGHT_DIR + "/Frame_000.jpg", tmp_path)
    with pytest.raises(RuntimeError):
        run_stereo_calibration(config, LEFT_DIR, str(tmp_path))


def test_not_folders():
    """
    Left and right must be folders.
    """
    with pytest.raises(RuntimeError):
        run_stereo_calibration(
            config, 'tests/data/laparoscope_calibration/left/left.ogv',
            RIGHT_DIR)


def test_unreadable_image(tmp_path):
    """
    A file that looks like an image, but can't be decoded, is an error.
    """
    left = tmp_path / "left"
    right = tmp_path / "right"
    shutil.copytree(LEFT_DIR, left)
    shutil.copytree(RIGHT_DIR, right)
    with open(left / "Frame_000.jpg", "r+b") as image_file:
        image_file.truncate(16)
    with pytest.raises(RuntimeError):
        run_stereo_calibration(config, str(left), str(right))
