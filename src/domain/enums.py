from enum import Enum


class ReportTargetType(str, Enum):
    RIDE = "RIDE"
    USER = "USER"


class ReportStatus(str, Enum):
    PENDING = "PENDING"
    REVIEWED = "REVIEWED"
    RESOLVED = "RESOLVED"
    REJECTED = "REJECTED"
