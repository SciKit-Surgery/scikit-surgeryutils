# coding=utf-8

""" CLI for sksurgerystereocalibration app. """
import argparse
from sksurgerycore.configuration.configuration_manager import \
    ConfigurationManager
from sksurgeryutils import __version__
from sksurgeryutils.ui.sksurgerystereocalibration_app import \
    run_stereo_calibration


def main(args=None):
    """ Entry point for sksurgerystereocalibration. """

    parser = argparse.ArgumentParser(
        description='sksurgerystereocalibration: calibrates a stereo camera '
                    'from a folder of left images and a folder of right '
                    'images. Each folder is sorted by file name, and images '
                    'are paired by position, so both folders must contain '
                    'the same number of images.')

    parser.add_argument("-c", "--config",
                        required=True,
                        type=str,
                        help="Configuration file containing the parameters "
                             "(see config/stereo_calibration_charuco_plus_"
                             "chessboard_conf.json for example).")

    parser.add_argument("-l", "--left",
                        required=True,
                        type=str,
                        help="Folder of left images.")

    parser.add_argument("-r", "--right",
                        required=True,
                        type=str,
                        help="Folder of right images.")

    parser.add_argument("-o", "--output",
                        required=False,
                        type=str,
                        help="Optional directory to save to.")

    parser.add_argument("-p", "--prefix",
                        required=False,
                        type=str,
                        help="Optional filename prefix to save to.")

    version_string = __version__
    friendly_version_string = version_string if version_string else 'unknown'
    parser.add_argument(
        "-v", "--version",
        action='version',
        version='sksurgerystereocalibration version '
                + friendly_version_string)

    args = parser.parse_args(args)

    configurer = ConfigurationManager(args.config)
    configuration = configurer.get_copy()

    run_stereo_calibration(configuration,
                           args.left,
                           args.right,
                           args.output,
                           args.prefix
                           )
