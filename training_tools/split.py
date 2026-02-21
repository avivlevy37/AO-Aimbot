"""
A script that's intended to split the data randomly to training
and validation sets.
"""
# PYTHON_ARGCOMPLETE_OK
import argparse
from pathlib import Path
from random import shuffle
from typing import Iterable

from argcomplete import autocomplete


def parse_args() -> argparse.Namespace:
    """
    Parses the arguments passed to the program execution.
    
    :return: The parsed arguments.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        '--images',
        default=Path('dataset/images'),
        type=Path,
    )
    parser.add_argument(
        '--labels',
        default=Path('dataset/labels'),
        type=Path,
    )
    parser.add_argument(
        '--destination',
        default=Path('dataset'),
        type=Path,
    )
    parser.add_argument(
        '--train-ratio',
        '--train-to-val-ratio',
        default=0.8,
        type=float,
    )
    autocomplete(parser)
    return parser.parse_args()


def split_images(images: Iterable[Path],
                 ratio: float) -> tuple[list[Path], list[Path]]:
    """
    Split an iterable of images to two.

    :param images: An iterable of image paths.
    :param ratio: The ratio between the prior and latter split parts.
    :return: Two image lists,
             with a approximately the requested length ratio.
    """
    assert 0 < ratio < 1, ratio
    image_list = list(images)
    shuffle(image_list)
    split_index = int(ratio * len(image_list))
    return image_list[:split_index], image_list[split_index:]


def move_image_group(image_group: Iterable[Path],
                     group_destination: Path,
                     labels: dict[str, Path]) -> None:
    """
    Move the group of images to a new destination with two
    subdirectories: 'images' and 'labels'.
    Move the labels with matching image stems (excluding the extension)
    alongside the images, under labels/ in the destination.

    :param image_group: An iterable of image paths to move.
    :param group_destination: The parent directory of the destination
                              images and labels.
    :param labels: A dictionary, where the file name stems
                   (no extension) point to the full label file paths.
    """
    assert not group_destination.exists()
    group_destination.mkdir()

    label_destination = group_destination / 'labels'
    label_destination.mkdir()

    image_destination = group_destination / 'images'
    image_destination.mkdir()

    for image in image_group:
        label = labels[image.stem]
        label.rename(label_destination / label.name)

        image.rename(image_destination / image.name)


def main() -> None:
    """
    The main function.
    """
    args = parse_args()

    assert args.images.is_dir()
    assert args.labels.is_dir()

    destination_path: Path = args.destination
    assert destination_path.is_dir() or not destination_path.exists()
    if not destination_path.exists():
        destination_path.mkdir(parents=True)

    labels: dict[str, Path] = {
        label.stem: label
        for label in args.labels.iterdir()
    }
    for images, destination in zip(
            split_images(args.images.iterdir(), args.train_ratio),
            [destination_path / 'train', destination_path / 'val'],
    ):
        move_image_group(images, destination, labels)

    args.images.rmdir()
    args.labels.rmdir()


if __name__ == '__main__':
    main()
