from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class LighthouseResult(BaseModel):
    performance: float
    accessibility: float
    seo: float
    best_practices: float

    @property
    def combined(self) -> float:
        return (self.performance + self.accessibility + self.seo + self.best_practices) / 4


class ScreenshotAnalysis(BaseModel):
    visual_score: float          # 0-100 (higher = better design quality)
    issues: list[str]
    mobile_responsive: bool


class WebsiteEvaluation(BaseModel):
    id: Optional[int] = None
    company_id: int
    lighthouse_performance: Optional[float] = None
    lighthouse_accessibility: Optional[float] = None
    lighthouse_seo: Optional[float] = None
    lighthouse_best_practices: Optional[float] = None
    lighthouse_combined: Optional[float] = None
    visual_score: Optional[float] = None
    visual_issues: list[str] = []
    mobile_responsive: Optional[bool] = None
    is_bad: bool = False
    evaluated_at: Optional[datetime] = None

    def compute_is_bad(self, thresholds: dict) -> bool:
        # Visual score is the primary signal — below threshold means bad website
        visual_max = thresholds.get("visual_score_max", 60)
        if self.visual_score is not None and self.visual_score < visual_max:
            return True
        if self.lighthouse_combined is not None:
            if self.lighthouse_combined < thresholds["lighthouse_combined_max"]:
                return True
        for score in [
            self.lighthouse_performance,
            self.lighthouse_accessibility,
            self.lighthouse_seo,
            self.lighthouse_best_practices,
        ]:
            if score is not None and score < thresholds["lighthouse_single_category_max"]:
                return True
        if self.mobile_responsive is False:
            return True
        return False
