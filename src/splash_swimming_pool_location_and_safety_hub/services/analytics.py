"""Read-only analytical use cases."""
from ..repositories.analytics import AnalyticsRepository


class AnalyticsService:
    def __init__(self, analytics: AnalyticsRepository):
        self.analytics = analytics

    def summary(self) -> dict:
        return self.analytics.summary()
