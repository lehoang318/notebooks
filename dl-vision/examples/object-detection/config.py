from pathlib import Path
import torch

# Dataset paths
DATASET_ROOT = Path("/mnt/wspace/oss/kaggle/driver-monitoing-system")
TRAIN_IMG_DIR = DATASET_ROOT / "train" / "images"
TRAIN_LABEL_DIR = DATASET_ROOT / "train" / "labels"
VAL_IMG_DIR = DATASET_ROOT / "valid" / "images"
VAL_LABEL_DIR = DATASET_ROOT / "valid" / "labels"
TEST_IMG_DIR = DATASET_ROOT / "test" / "images"
TEST_LABEL_DIR = DATASET_ROOT / "test" / "labels"

# Classes (index 0 is reserved for background by Faster R-CNN)
CLASS_NAMES = ["Open Eye", "Closed Eye", "Cigarette", "Phone", "Seatbelt"]
NUM_CLASSES = len(CLASS_NAMES) + 1  # +1 for background

# Training hyperparameters
BATCH_SIZE = 16
NUM_WORKERS = 0
MOMENTUM = 0.9
WEIGHT_DECAY = 1e-4

# Model
BACKBONE = "fasterrcnn_resnet50_fpn_v2"

# Output
OUTPUT_DIR = Path(__file__).parent / "outputs"
TENSORBOARD_DIR = OUTPUT_DIR / "tensorboard"

# Device
DEVICE = torch.device("cuda") if torch.cuda.is_available() else torch.device("cpu")

# Min/Max input sizes for FPN
MIN_SIZE = 320
MAX_SIZE = 480
