# coding=utf-8

"""
Stereo camera calibration from two folders of images, with no GUI.
"""

import os
import cv2
import sksurgerycalibration.video.video_calibration_driver_stereo as sc
import sksurgeryutils.utils.image_folder_utils as ifu
import sksurgeryutils.utils.point_detector_utils as pdu


def _print_results(proj_err, recon_err, params):
    """
    Prints the stereo calibration results.
    """
    print("Reprojection (2D) error is:" + str(proj_err))
    print("Reconstruction (3D) error is:" + str(recon_err))
    print("Left intrinsics are:")
    print(params.left_params.camera_matrix)
    print("Left distortion coefficients are:")
    print(params.left_params.dist_coeffs)
    print("Right intrinsics are:")
    print(params.right_params.camera_matrix)
    print("Right distortion coefficients are:")
    print(params.right_params.dist_coeffs)
    print("Left to right rotation is:")
    print(params.l2r_rmat)
    print("Left to right translation is:")
    print(params.l2r_tvec)


# pylint: disable=too-many-locals
def run_stereo_calibration(configuration,
                           left_dir,
                           right_dir,
                           output_dir=None,
                           file_prefix=None
                           ):
    """
    Runs stereo calibration on two folders of images.

    Every image OpenCV can read in each folder is used. Both folders are
    sorted by file name, and images are paired by position, so both folders
    must contain the same number of images. A pair is used only if enough
    points are detected in both the left and right images.

    :param configuration: dictionary of configuration data. "method" is
        either "chessboard" or "charuco_plus_chessboard", see
        config/stereo_calibration_charuco_plus_chessboard_conf.json.
    :param left_dir: folder of left images.
    :param right_dir: folder of right images.
    :param output_dir: optional directory to save calibration to.
    :param file_prefix: optional file name prefix when saving.
    :return: reprojection error, reconstruction error, StereoCalibrationParams
    :raises RuntimeError: if folders are invalid, or don't match.
    :raises ValueError: if the configuration is invalid, or too few
        image pairs had enough points detected.
    """
    if configuration is None:
        raise ValueError("You must provide a configuration file. (see "
                         "config/stereo_calibration_charuco_plus_chessboard"
                         "_conf.json for example).")

    left_files, right_files = ifu.get_stereo_image_files(left_dir, right_dir)

    _, detector, minimum_points = pdu.create_point_detector(configuration)
    minimum_views = configuration.get("minimum number of views", 5)

    # Same detector for both, as it's the same calibration pattern.
    calibrator = sc.StereoVideoCalibrationDriver(detector,
                                                 detector,
                                                 minimum_points)

    for left_file, right_file in zip(left_files, right_files):

        left_image = cv2.imread(left_file)
        right_image = cv2.imread(right_file)
        if left_image is None or right_image is None:
            raise RuntimeError("Failed to read image pair:"
                               + left_file + ", " + right_file)

        number_of_views = calibrator.get_number_of_views()
        pair = os.path.basename(left_file) + ", " \
            + os.path.basename(right_file)

        try:
            number_left, number_right = \
                calibrator.grab_data(left_image, right_image)
        except ValueError as error:
            # e.g. no chessboard, when "error if no chessboard" is true.
            print("Skipped " + pair + ": " + str(error))
            continue

        if calibrator.get_number_of_views() == number_of_views:
            print("Skipped " + pair + ": not enough points, left="
                  + str(number_left) + ", right=" + str(number_right))
        else:
            print("Using " + pair + ": left=" + str(number_left)
                  + ", right=" + str(number_right) + " points")

    number_of_views = calibrator.get_number_of_views()
    print("Using " + str(number_of_views) + " of "
          + str(len(left_files)) + " image pairs.")

    if number_of_views < minimum_views:
        raise ValueError("Only " + str(number_of_views)
                         + " image pairs had enough points, but "
                         + str(minimum_views) + " are needed.")

    proj_err, recon_err, params = calibrator.calibrate()
    _print_results(proj_err, recon_err, params)

    if file_prefix is not None and output_dir is None:
        output_dir = os.getcwd() # pylint: disable=no-member

    if output_dir is not None:
        if not os.path.isdir(output_dir): # pylint: disable=no-member
            os.makedirs(output_dir) # pylint: disable=no-member
        calibrator.save_data(output_dir, file_prefix)
        calibrator.save_params(output_dir, file_prefix)
        print("Saved calibration to:" + output_dir)

    return proj_err, recon_err, params
