"""Allow running the package as: python -m smart_attendance"""

from smart_attendance.cli import main
import sys

sys.exit(main())