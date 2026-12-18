# coding=utf-8

""" Creates scikit-surgeryimage point detectors from configuration data. """

import cv2
import sksurgeryimage.calibration.chessboard_point_detector as cpd
import sksurgeryimage.calibration.charuco_plus_chessboard_point_detector \
    as cpcpd

CHESSBOARD = "chessboard"
CHARUCO_PLUS_CHESSBOARD = "charuco_plus_chessboard"
SUPPORTED_METHODS = (CHESSBOARD, CHARUCO_PLUS_CHESSBOARD)


def get_aruco_dictionary(dictionary):
    """
    Returns an OpenCV ArUco dictionary.

    :param dictionary: Either the name of an OpenCV predefined dictionary,
        e.g. "DICT_4X4_250", or the integer value of that enum.
    :return: cv2.aruco.Dictionary
    :raises ValueError: if the dictionary is not recognised.
    """
    if isinstance(dictionary, str):
        if not dictionary.startswith("DICT_") \
                or not hasattr(cv2.aruco, dictionary):
            raise ValueError("Unknown ArUco dictionary:" + dictionary)
        dictionary = getattr(cv2.aruco, dictionary)

    if isinstance(dictionary, bool) or not isinstance(dictionary, int):
        raise ValueError("ArUco dictionary should be a name, "
                         "like DICT_4X4_250, or an int.")

    return cv2.aruco.getPredefinedDictionary(dictionary)


def create_point_detector(configuration):
    """
    Creates a point detector, as specified by configuration["method"].

    Supported methods are "chessboard" (the default) and
    "charuco_plus_chessboard". See config/video_chessboard_conf.json
    and config/video_charuco_plus_chessboard_conf.json for the parameters.

    :param configuration: dictionary of configuration data.
    :return: (method, detector, minimum number of points per frame)
    :raises ValueError: if the method is not supported, or parameters invalid.
    """
    method = configuration.get("method", CHESSBOARD)

    if method == CHESSBOARD:
        size = configuration.get("square size in mm", 3)
        corners = configuration.get("corners", [14, 10])
        detector = cpd.ChessboardPointDetector(corners, size)
        return method, detector, corners[0] * corners[1]

    if method == CHARUCO_PLUS_CHESSBOARD:
        minimum_points = configuration.get("minimum number of points", 50)
        detector = cpcpd.CharucoPlusChessboardPointDetector(
            get_aruco_dictionary(
                configuration.get("dictionary", "DICT_4X4_250")),
            number_of_charuco_squares=tuple(
                configuration.get("charuco squares", [19, 26])),
            size_of_charuco_squares=(
                configuration.get("charuco square size in mm", 5),
                configuration.get("charuco marker size in mm", 4)),
            start_id=configuration.get("charuco start id", 0),
            use_chessboard_inset=configuration.get("use chessboard inset",
                                                   True),
            number_of_chessboard_squares=tuple(
                configuration.get("chessboard squares", [9, 14])),
            chessboard_square_size=configuration.get(
                "chessboard square size in mm", 3),
            chessboard_id_offset=configuration.get("chessboard id offset",
                                                   500),
            minimum_number_of_points=minimum_points,
            error_if_no_chessboard=configuration.get("error if no chessboard",
                                                     False),
            error_if_no_charuco=configuration.get("error if no charuco",
                                                  False),
            legacy_pattern=configuration.get("legacy pattern", True))
        return method, detector, minimum_points

    raise ValueError("Calibration method '" + str(method)
                     + "' is not supported. Should be one of: "
                     + str(SUPPORTED_METHODS))
