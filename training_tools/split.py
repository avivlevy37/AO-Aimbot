"""
A script that's intended to split the data randomly to training
and validation sets.
"""
# PYTHON_ARGCOMPLETE_OK
import argparse
from pathlib import Path
from random import shuffle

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
        '--train-to-val-ratio',
        '--train-ratio',
        default=0.8,
        type=float,
    )
    autocomplete(parser)
    return parser.parse_args()


def main() -> None:
    """
    The main function.
    """
    args = parse_args()

    image_path: Path = args.images
    assert image_path.is_dir()

    ratio: float = args.train_to_val_ratio
    assert 0 < ratio < 1

    label_path: Path = args.labels
    assert label_path.is_dir()

    destination_path: Path = args.destination
    assert destination_path.is_dir() or not destination_path.exists()
    if not destination_path.exists():
        destination_path.mkdir(parents=True)

    images = list(image_path.iterdir())
    shuffle(images)

    split_index = int(len(images) * ratio)
    train_images = images[:split_index]
    val_images = images[split_index:]

    labels = {label.stem: label for label in label_path.iterdir()}

    for image_group, group_destination in zip(
        [train_images, val_images],
        [destination_path / 'train', destination_path / 'val'],
    ):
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
    
    image_path.rmdir()
    label_path.rmdir()


if __name__ == '__main__':
    main()
