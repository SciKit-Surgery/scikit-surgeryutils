"""Tests for reading folders of images."""
import os
import shutil
import pytest
import sksurgeryutils.utils.image_folder_utils as ifu

LEFT = 'tests/data/laparoscope_calibration/left'
RIGHT = 'tests/data/laparoscope_calibration/right'


def test_get_image_files_ignores_non_images_and_sorts_numerically():
    files = ifu.get_image_files(LEFT)
    names = [os.path.basename(f) for f in files]
    # Folder also contains .txt files and a .ogv video.
    assert len(names) == 9
    assert all(name.endswith('.png') for name in names)
    assert names[0] == 'left-798.png'
    assert names[-1] == 'left-4848.png'


def test_get_image_files_invalid():
    with pytest.raises(RuntimeError):
        ifu.get_image_files(None)
    with pytest.raises(RuntimeError):
        ifu.get_image_files('not a directory')
    with pytest.raises(RuntimeError):
        ifu.get_image_files('tests/data/laparoscope_calibration/cbh-viking')


def test_get_stereo_image_files_pairs_by_sorted_order():
    left, right = ifu.get_stereo_image_files(LEFT, RIGHT)
    assert len(left) == len(right) == 9
    for left_file, right_file in zip(left, right):
        assert os.path.basename(left_file).replace('left', '') \
            == os.path.basename(right_file).replace('right', '')


def test_get_stereo_image_files_mismatched(tmp_path):
    shutil.copy(RIGHT + '/right-798.png', tmp_path)
    with pytest.raises(RuntimeError):
        ifu.get_stereo_image_files(LEFT, str(tmp_path))
