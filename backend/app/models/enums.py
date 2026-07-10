from enum import StrEnum


class LeadStatus(StrEnum):
    NEW = "NEW"
    IN_PROGRESS = "IN_PROGRESS"
    ANSWERED = "ANSWERED"
    CLOSED = "CLOSED"


class TelegramAccountStatus(StrEnum):
    INACTIVE = "INACTIVE"
    CONNECTING = "CONNECTING"
    ACTIVE = "ACTIVE"
    FLOOD_WAIT = "FLOOD_WAIT"
    UNAUTHORIZED = "UNAUTHORIZED"
    ERROR = "ERROR"