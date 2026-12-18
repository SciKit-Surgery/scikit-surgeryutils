"""Tests for stereo calibration command line application."""
import pytest
from sksurgeryutils.ui.sksurgerystereocalibration_command_line import main


def test_cl_no_args():
    """
    Config, left and right are required.
    """
    with pytest.raises(SystemExit) as pytest_wrapped_e:
        main([])
    assert pytest_wrapped_e.value.code == 2


def test_cl_with_config(tmp_path):
    """
    Run command line app with example config and test data.
    """
    main(['-c', 'config/stereo_calibration_charuco_plus_chessboard_conf.json',
          '-l', 'tests/data/charuco_plus_chessboard_stereo/left',
          '-r', 'tests/data/charuco_plus_chessboard_stereo/right',
          '-o', str(tmp_path)
          ])
    assert (tmp_path / "calib.l2r.txt").is_file()
