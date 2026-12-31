import enum


class BusTypeEnum(str, enum.Enum):
    ORDINARY = "ORDINARY"
    FAST = "FAST"
    SUPER_FAST = "SUPER_FAST"
    SWIFT = "SWIFT"
    AC = "AC"
    SUPER_EXPRESS = "SUPER_EXPRESS"
    TOWN_TO_TOWN = "TOWN_TO_TOWN"
    LOW_FLOOR_AC = "LOW_FLOOR_AC"
    GARUDA = "GARUDA"
    CITY = "CITY"
    UNKNOWN = "UNKNOWN"


class BusStateEnum(str, enum.Enum):
    MOVING = "MOVING"
    APPROACHING_STOP = "APPROACHING_STOP"
    ARRIVED = "ARRIVED"
    STOPPED = "STOPPED"
    DEPARTED = "DEPARTED"
    TRAFFIC_DELAY = "TRAFFIC_DELAY"
    UNEXPECTED_STOP = "UNEXPECTED_STOP"
    POSSIBLE_INCIDENT = "POSSIBLE_INCIDENT"
    OFFLINE = "OFFLINE"
    UNKNOWN = "UNKNOWN"


class JourneyStatusEnum(str, enum.Enum):
    ACTIVE = "ACTIVE"
    COMPLETED = "COMPLETED"
    ABANDONED = "ABANDONED"
    EXPIRED = "EXPIRED"


class MotionStateEnum(str, enum.Enum):
    STATIONARY = "STATIONARY"
    WALKING = "WALKING"
    RUNNING = "RUNNING"
    CYCLING = "CYCLING"
    VEHICLE = "VEHICLE"
    UNKNOWN = "UNKNOWN"


class EventTypeEnum(str, enum.Enum):
    ARRIVED_STOP = "ARRIVED_STOP"
    DEPARTED_STOP = "DEPARTED_STOP"
    TRAFFIC_DELAY = "TRAFFIC_DELAY"
    UNEXPECTED_STOP = "UNEXPECTED_STOP"
    POSSIBLE_INCIDENT = "POSSIBLE_INCIDENT"
    GPS_LOST = "GPS_LOST"
    ROUTE_DEVIATION = "ROUTE_DEVIATION"


class IncidentTypeEnum(str, enum.Enum):
    HEAVY_TRAFFIC = "HEAVY_TRAFFIC"
    BREAKDOWN = "BREAKDOWN"
    ROAD_BLOCKED = "ROAD_BLOCKED"
    ACCIDENT = "ACCIDENT"
    BUS_CANCELLED = "BUS_CANCELLED"
    BUS_NOT_STOPPING = "BUS_NOT_STOPPING"
    OTHER = "OTHER"


class ConfidenceLevelEnum(str, enum.Enum):
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    UNKNOWN = "UNKNOWN"


class TripStatusEnum(str, enum.Enum):
    SCHEDULED = "SCHEDULED"
    ACTIVE = "ACTIVE"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"


class DataSourceEnum(str, enum.Enum):
    LIVE = "LIVE"
    SCHEDULED = "SCHEDULED"
    DEMO = "DEMO"
    ESTIMATED = "ESTIMATED"
    GTFS = "GTFS"
    OSM = "OSM"


class NotificationTypeEnum(str, enum.Enum):
    BUS_APPROACHING = "BUS_APPROACHING"
    BUS_ARRIVING = "BUS_ARRIVING"
    BUS_DEPARTED = "BUS_DEPARTED"
    DELAY = "DELAY"
    TRAFFIC = "TRAFFIC"
    POSSIBLE_INCIDENT = "POSSIBLE_INCIDENT"
    DISRUPTION = "DISRUPTION"
    JOURNEY_END = "JOURNEY_END"
    GENERAL = "GENERAL"


class UserRoleEnum(str, enum.Enum):
    PASSENGER = "passenger"
    TOURIST = "tourist"
    DRIVER = "driver"
    CONDUCTOR = "conductor"
    FLEET_MANAGER = "fleet_manager"
    OPERATOR_ADMIN = "operator_admin"
    INSTITUTION_COORDINATOR = "institution_coordinator"
    ADMIN = "admin"
    SUPPORT = "support"


class TransportCategoryEnum(str, enum.Enum):
    BUS = "bus"
    RAILWAY = "railway"
    METRO = "metro"
    FERRY = "ferry"
    AIRPORT = "airport"
    TAXI = "taxi"
    PARKING_INTERCHANGE = "parking_interchange"
    OTHER = "other"


class VerificationStatusEnum(str, enum.Enum):
    OSM_IMPORTED = "osm_imported"
    AUTOMATICALLY_VALIDATED = "automatically_validated"
    COMMUNITY_REPORTED = "community_reported"
    OPERATOR_VERIFIED = "operator_verified"
    ADMIN_VERIFIED = "admin_verified"


class DataQualityStatusEnum(str, enum.Enum):
    EXCELLENT = "excellent"
    GOOD = "good"
    FAIR = "fair"
    INCOMPLETE = "incomplete"
    INVALID = "invalid"
