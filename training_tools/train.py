"""
A module intended to run the training process of a YOLO model.
"""
import argparse
from pathlib import Path

from ultralytics.models import YOLO

SCRIPT_DIR = Path(__file__).absolute().parent


def parse_args() -> argparse.Namespace:
    """
    Parses the arguments passed to the program execution.
    
    :return: The parsed arguments.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    model_group = parser.add_mutually_exclusive_group(required=True)
    model_group.add_argument('--model-path', type=Path)
    model_group.add_argument('--model-name')
    parser.add_argument(
        '--dataset-yaml',
        type=Path,
        default=SCRIPT_DIR.parent / 'roblox_dataset.yaml',
    )
    return parser.parse_args()


def main() -> None:
    """
    The main function.
    """
    args = parse_args()
    model_path: Path | None = args.model_path
    if model_path is not None:
        assert model_path.is_file()
    dataset_yaml: Path = args.dataset_yaml
    assert dataset_yaml.is_file()

    model = YOLO(model_path or args.model_name)
    model.train(  # type: ignore
        data=dataset_yaml,
        epochs=300,
        imgsz=768,
        batch=16,
        device=0,
    )


if __name__ == '__main__':
    main()
