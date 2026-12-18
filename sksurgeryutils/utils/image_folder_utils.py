# coding=utf-8

""" Utilities to find and pair up folders of images. """

import os
import re
import cv2


def _natural_sort_key(file_name):
    """
    Sort key so that "image2.png" comes before "image10.png".
    """
    return [int(token) if token.isdigit() else token.lower()
            for token in re.split(r'(\d+)', os.path.basename(file_name))]


def get_image_files(directory):
    """
    Returns all files in a directory that OpenCV can read as images,
    sorted by file name (numbers within names are sorted numerically).

    :param directory: folder of images.
    :return: list of file paths.
    :raises RuntimeError: if not a directory, or no readable images.
    """
    if not isinstance(directory, str) or not os.path.isdir(directory): # pylint: disable=no-member
        raise RuntimeError("Image folder:" + str(directory)
                           + " is not a directory.")

    files = []
    for file_name in os.listdir(directory): # pylint: disable=no-member
        path = os.path.join(directory, file_name) # pylint: disable=no-member
        if os.path.isfile(path) and cv2.haveImageReader(path): # pylint: disable=no-member
            files.append(path)

    if not files:
        raise RuntimeError("Image folder:" + directory
                           + " contains no images readable by OpenCV.")

    files.sort(key=_natural_sort_key)
    return files


def get_stereo_image_files(left_directory, right_directory):
    """
    Returns the sorted image files from a left and a right folder,
    paired by position in the sorted list. Both folders must contain
    the same number of images.

    :return: list of left files, list of right files.
    :raises RuntimeError: if either folder is invalid, or counts differ.
    """
    left_files = get_image_files(left_directory)
    right_files = get_image_files(right_directory)

    if len(left_files) != len(right_files):
        raise RuntimeError("Left folder has " + str(len(left_files))
                           + " images, but right folder has "
                           + str(len(right_files)) + ".")

    return left_files, right_files
