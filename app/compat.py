import sys
import enum

if sys.version_info < (3, 11):
    try:
        from backports.strenum import StrEnum
        enum.StrEnum = StrEnum
    except ImportError:
        # Fallback if backports is not installed for some reason
        class StrEnum(str, enum.Enum):
            def __str__(self):
                return str(self.value)
        enum.StrEnum = StrEnum
