"""Enhanced Accountability Agent with Progress Tracking and Analytics."""
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
from collections import defaultdict

from sqlalchemy import and_
from sqlalchemy.ext.asyncio import AsyncSession

from ..database.database import get_db
from ..models.models import Goal, DailyPlan


@dataclass
class ProgressMetrics:
    """Progress metrics for comprehensive tracking."""
    total_goals: int = 0
    active_goals: int = 0
    completed_goals: int = 0
    overdue_goals: int = 0
    completion_rate: float = 0.0
    average_completion_time: Optional[float] = None  # days
    streak_days: int = 0
    weekly_completion_rate: float = 0.0
    monthly_completion_rate: float = 0.0
    goal_categories: Optional[Dict[str, int]] = None

    def __post_init__(self):
        if self.goal_categories is None:
            self.goal_categories = {}


@dataclass
class GoalProgress:
    """Detailed progress information for a specific goal."""
    goal_id: str
    title: str
    category: str
    status: str
    created_at: datetime
    target_date: Optional[datetime]
    days_remaining: Optional[int]
    completion_percentage: float
    tasks_completed: int
    total_tasks: int
    last_activity: Optional[datetime]
    streak_days: int
    weekly_progress: List[Dict[str, Any]]
    blockers: List[str]
    achievements: List[str]


@dataclass
class TrendAnalysis:
    """Trend analysis for progress patterns."""
    overall_trend: str  # 'improving', 'declining', 'stable'
    weekly_trend: List[float]
    monthly_trend: List[float]
    peak_performance_days: List[str]
    low_performance_days: List[str]
    consistency_score: float  # 0-100
    recommendations: List[str]


class AccountabilityAgent:
    """Enhanced accountability agent with comprehensive progress tracking."""

    def __init__(self):
        self.session: Optional[AsyncSession] = None

    async def __aenter__(self):
        # Note: get_db is an async generator, we need to handle it differently
        # For now, we'll create a session directly
        from ..database.database import async_session_factory
        self.session = async_session_factory()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
            self.session = None

    async def get_progress_metrics(self, user_id: str) -> ProgressMetrics:
        """Calculate comprehensive progress metrics for a user."""
        if not self.session:
            async with self as agent:
                return await agent.get_progress_metrics(user_id)

        # Get all goals for the user
        from sqlalchemy import select
        goals_query = await self.session.execute(
            select(Goal).filter(Goal.user_id == user_id)
        )
        goals = goals_query.scalars().all()

        total_goals = len(goals)
        active_goals = len([g for g in goals if g.status == 'active'])
        completed_goals = len([g for g in goals if g.status == 'completed'])

        # Calculate overdue goals
        now = datetime.now(timezone.utc)
        overdue_goals = len([
            g for g in goals
            if g.target_date and g.target_date < now and g.status == 'active'
        ])

        # Calculate completion rate
        if total_goals > 0:
            completion_rate = completed_goals / total_goals * 100
        else:
            completion_rate = 0.0

        # Calculate average completion time
        completed_goals_with_dates = [
            g for g in goals
            if g.status == 'completed' and g.created_at and g.target_date
        ]
        if completed_goals_with_dates:
            total_days = sum([
                (g.target_date - g.created_at).days
                for g in completed_goals_with_dates
            ])
            avg_completion_days = total_days / len(completed_goals_with_dates)
        else:
            avg_completion_days = None

        # Calculate current streak
        streak_days = await self._calculate_streak(user_id)

        # Calculate weekly/monthly completion rates
        weekly_rate = await self._calculate_period_completion_rate(
            user_id, days=7
        )
        monthly_rate = await self._calculate_period_completion_rate(
            user_id, days=30
        )

        # Goal categories breakdown
        categories = defaultdict(int)
        for goal in goals:
            categories[goal.category] += 1

        return ProgressMetrics(
            total_goals=total_goals,
            active_goals=active_goals,
            completed_goals=completed_goals,
            overdue_goals=overdue_goals,
            completion_rate=completion_rate,
            average_completion_time=avg_completion_days,
            streak_days=streak_days,
            weekly_completion_rate=weekly_rate,
            monthly_completion_rate=monthly_rate,
            goal_categories=dict(categories)
        )

    async def get_goal_progress(
        self,
        user_id: str,
        goal_id: Optional[str] = None
    ) -> List[GoalProgress]:
        """Get detailed progress information for goals."""
        if not self.session:
            async with self as agent:
                return await agent.get_goal_progress(user_id, goal_id)

        # Get goals
        goals = await self._get_goals_for_progress(user_id, goal_id)
        progress_list = []

        for goal in goals:
            progress = await self._calculate_goal_progress_data(user_id, goal)
            progress_list.append(progress)

        return progress_list

    async def _get_goals_for_progress(
        self,
        user_id: str,
        goal_id: Optional[str]
    ) -> List[Goal]:
        """Get goals for progress calculation."""
        from sqlalchemy import select
        if goal_id:
            goals_query = await self.session.execute(
                select(Goal).filter(
                    and_(Goal.user_id == user_id, Goal.id == goal_id)
                )
            )
        else:
            goals_query = await self.session.execute(
                select(Goal).filter(Goal.user_id == user_id)
            )
        return goals_query.scalars().all()

    async def _calculate_goal_progress_data(
        self,
        user_id: str,
        goal: Goal
    ) -> GoalProgress:
        """Calculate progress data for a specific goal."""
        # Get daily plans for this goal
        from sqlalchemy import select
        plans_query = await self.session.execute(
            select(DailyPlan).filter(
                and_(DailyPlan.user_id == user_id,
                     DailyPlan.goal_id == goal.id)
            ).order_by(DailyPlan.plan_date.desc()).limit(7)
        )
        plans = plans_query.scalars().all()

        # Calculate completion metrics
        total_tasks = sum(len(plan.tasks) for plan in plans) if plans else 0
        completed_tasks = sum(
            len(plan.completed_tasks) for plan in plans
        ) if plans else 0

        if total_tasks > 0:
            completion_percentage = completed_tasks / total_tasks * 100
        else:
            completion_percentage = 0.0

        # Calculate days remaining
        days_remaining = None
        if goal.target_date:
            now = datetime.now(timezone.utc)
            days_remaining = max(0, (goal.target_date - now).days)

        # Get last activity
        last_activity = None
        if plans:
            last_activity = max(plan.created_at for plan in plans)

        # Calculate goal streak
        goal_streak = await self._calculate_goal_streak(user_id, goal.id)

        # Weekly progress data
        weekly_progress = self._build_weekly_progress_data(plans)

        # Analyze blockers and achievements
        blockers, achievements = self._analyze_goal_performance(
            completion_percentage, days_remaining
        )

        return GoalProgress(
            goal_id=str(goal.id),
            title=goal.title,
            category=goal.category,
            status=goal.status,
            created_at=goal.created_at,
            target_date=goal.target_date,
            days_remaining=days_remaining,
            completion_percentage=completion_percentage,
            tasks_completed=completed_tasks,
            total_tasks=total_tasks,
            last_activity=last_activity,
            streak_days=goal_streak,
            weekly_progress=weekly_progress,
            blockers=blockers,
            achievements=achievements
        )

    def _build_weekly_progress_data(
            self,
            plans: List[DailyPlan]
    ) -> List[Dict[str, Any]]:
        """Build weekly progress data structure."""
        weekly_progress = []
        for plan in plans:
            if plan.tasks:
                rate = len(plan.completed_tasks) / len(plan.tasks) * 100
            else:
                rate = 0.0

            weekly_progress.append({
                'date': plan.plan_date.isoformat(),
                'completion_rate': rate,
                'tasks_completed': len(plan.completed_tasks),
                'total_tasks': len(plan.tasks)
            })
        return weekly_progress

    def _analyze_goal_performance(
        self,
        completion_percentage: float,
        days_remaining: Optional[int]
    ) -> Tuple[List[str], List[str]]:
        """Analyze goal performance and return blockers/achievements."""
        blockers = []
        achievements = []

        if (completion_percentage < 50 and
                days_remaining is not None and
                days_remaining < 7):
            blockers.append("Low progress with approaching deadline")
        elif completion_percentage > 80:
            achievements.append("Excellent progress on this goal")

        return blockers, achievements

    async def get_trend_analysis(self, user_id: str) -> TrendAnalysis:
        """Analyze progress trends and patterns."""
        if not self.session:
            async with self as agent:
                return await agent.get_trend_analysis(user_id)

        # Get daily completion rates
        daily_rates = await self._get_daily_completion_rates(user_id)

        # Calculate overall trend
        overall_trend = self._calculate_overall_trend(daily_rates)

        # Calculate weekly and monthly trends
        trends = self._calculate_period_trends(daily_rates)
        weekly_trend, monthly_trend = trends

        # Analyze performance by day of week
        peak_days, low_days = await self._analyze_day_performance(user_id)

        # Calculate consistency score
        consistency_score = self._calculate_consistency_score(daily_rates)

        # Generate recommendations
        recommendations = self._generate_trend_recommendations(
            overall_trend, consistency_score, peak_days
        )

        return TrendAnalysis(
            overall_trend=overall_trend,
            weekly_trend=weekly_trend,
            monthly_trend=monthly_trend,
            peak_performance_days=peak_days,
            low_performance_days=low_days,
            consistency_score=consistency_score,
            recommendations=recommendations
        )

    async def _get_daily_completion_rates(self, user_id: str) -> List[float]:
        """Get daily completion rates for the last 30 days."""
        thirty_days_ago = datetime.now(timezone.utc) - timedelta(days=30)
        from sqlalchemy import select
        plans_query = await self.session.execute(
            select(DailyPlan).filter(
                and_(
                    DailyPlan.user_id == user_id,
                    DailyPlan.created_at >= thirty_days_ago
                )
            ).order_by(DailyPlan.created_at)
        )
        plans = plans_query.scalars().all()

        # Calculate daily completion rates
        daily_rates = []
        current_date = thirty_days_ago.date()
        end_date = datetime.now(timezone.utc).date()

        plans_by_date = {plan.plan_date.date(): plan for plan in plans}

        while current_date <= end_date:
            plan = plans_by_date.get(current_date)
            if plan and plan.tasks:
                total_tasks = len(plan.tasks)
                completed = len(plan.completed_tasks)
                rate = (completed / total_tasks * 100
                        if total_tasks > 0 else 0.0)
            else:
                rate = 0.0
            daily_rates.append(rate)
            current_date += timedelta(days=1)

        return daily_rates

    def _calculate_overall_trend(self, daily_rates: List[float]) -> str:
        """Calculate overall trend from daily rates."""
        if len(daily_rates) < 7:
            return 'stable'

        recent_week = daily_rates[-7:]
        previous_week = (
            daily_rates[-14:-7] if len(daily_rates) >= 14
            else daily_rates[:7]
        )

        recent_avg = sum(recent_week) / len(recent_week)
        previous_avg = sum(previous_week) / len(previous_week)

        if recent_avg > previous_avg + 5:
            return 'improving'
        elif recent_avg < previous_avg - 5:
            return 'declining'
        else:
            return 'stable'

    def _calculate_period_trends(
        self,
        daily_rates: List[float]
    ) -> Tuple[List[float], List[float]]:
        """Calculate weekly and monthly trends."""
        weekly_trend = []
        monthly_trend = []

        # Group by weeks
        for i in range(0, len(daily_rates), 7):
            week_rates = daily_rates[i:i+7]
            if week_rates:
                weekly_trend.append(sum(week_rates) / len(week_rates))

        # Monthly trend (simplified)
        if len(daily_rates) >= 30:
            monthly_avg = sum(daily_rates) / len(daily_rates)
            monthly_trend = [monthly_avg]

        return weekly_trend, monthly_trend

    async def _analyze_day_performance(
        self,
        user_id: str
    ) -> Tuple[List[str], List[str]]:
        """Analyze performance by day of week."""
        thirty_days_ago = datetime.now(timezone.utc) - timedelta(days=30)
        from sqlalchemy import select
        plans_query = await self.session.execute(
            select(DailyPlan).filter(
                and_(
                    DailyPlan.user_id == user_id,
                    DailyPlan.created_at >= thirty_days_ago
                )
            )
        )
        plans = plans_query.scalars().all()

        day_names = [
            'Monday', 'Tuesday', 'Wednesday', 'Thursday',
            'Friday', 'Saturday', 'Sunday'
        ]
        day_performance = defaultdict(list)

        for plan in plans:
            day_name = day_names[plan.plan_date.weekday()]
            if plan.tasks:
                rate = len(plan.completed_tasks) / len(plan.tasks) * 100
            else:
                rate = 0.0
            day_performance[day_name].append(rate)

        avg_day_performance = {
            day: (sum(rates) / len(rates) if rates else 0.0)
            for day, rates in day_performance.items()
        }

        # Get top 2 peak and low days
        sorted_days = sorted(
            avg_day_performance.items(),
            key=lambda x: x[1],
            reverse=True
        )
        peak_days = [day for day, _ in sorted_days[:2]]
        low_days = [day for day, _ in sorted_days[-2:]]

        return peak_days, low_days

    def _calculate_consistency_score(self, daily_rates: List[float]) -> float:
        """Calculate consistency score from daily rates."""
        if not daily_rates:
            return 0.0

        mean_rate = sum(daily_rates) / len(daily_rates)
        variance = sum(
            (rate - mean_rate) ** 2 for rate in daily_rates
        ) / len(daily_rates)
        return max(0, 100 - (variance ** 0.5))

    def _generate_trend_recommendations(
        self,
        overall_trend: str,
        consistency_score: float,
        peak_days: List[str]
    ) -> List[str]:
        """Generate recommendations based on trend analysis."""
        recommendations = []

        if overall_trend == 'declining':
            recommendations.append(
                "Consider reviewing your daily planning strategy"
            )
        if consistency_score < 50:
            recommendations.append(
                "Try to establish more consistent daily routines"
            )
        if peak_days:
            best_day = peak_days[0]
            recommendations.append(
                f"You perform best on {best_day}s - "
                "schedule important tasks then"
            )

        return recommendations

    async def _calculate_streak(self, user_id: str) -> int:
        """Calculate current completion streak in days."""
        if not self.session:
            return 0

        # Get daily plans for the last 30 days
        thirty_days_ago = datetime.now(timezone.utc) - timedelta(days=30)
        from sqlalchemy import select
        plans_query = await self.session.execute(
            select(DailyPlan).filter(
                and_(
                    DailyPlan.user_id == user_id,
                    DailyPlan.plan_date >= thirty_days_ago.date()
                )
            ).order_by(DailyPlan.plan_date.desc())
        )
        plans = plans_query.scalars().all()

        # Group by date
        plans_by_date = {plan.plan_date: plan for plan in plans}

        streak = 0
        current_date = datetime.now(timezone.utc).date()

        while current_date >= thirty_days_ago.date():
            plan = plans_by_date.get(current_date)
            if not plan or not plan.tasks:
                break
            plan_tasks = len(plan.tasks)
            completed_count = len(plan.completed_tasks)
            if completed_count / plan_tasks >= 0.8:
                streak += 1
                current_date -= timedelta(days=1)
            else:
                break

        return streak

    async def _calculate_goal_streak(self, user_id: str, goal_id: str) -> int:
        """Calculate streak for a specific goal."""
        if not self.session:
            return 0

        # Get daily plans for this goal over the last 30 days
        thirty_days_ago = datetime.now(timezone.utc) - timedelta(days=30)
        from sqlalchemy import select
        plans_query = await self.session.execute(
            select(DailyPlan).filter(
                and_(
                    DailyPlan.user_id == user_id,
                    DailyPlan.goal_id == goal_id,
                    DailyPlan.plan_date >= thirty_days_ago.date()
                )
            ).order_by(DailyPlan.plan_date.desc())
        )
        plans = plans_query.scalars().all()

        streak = 0
        current_date = datetime.now(timezone.utc).date()

        while current_date >= thirty_days_ago.date():
            day_plans = [
                p for p in plans if p.plan_date == current_date
            ]
            if day_plans:
                total_tasks = sum(len(p.tasks) for p in day_plans)
                completed_tasks = sum(
                    len(p.completed_tasks) for p in day_plans
                )
                if total_tasks > 0 and (completed_tasks / total_tasks) >= 0.8:
                    streak += 1
                    current_date -= timedelta(days=1)
                else:
                    break
            else:
                break

        return streak

    async def _calculate_period_completion_rate(
            self, user_id: str, days: int
    ) -> float:
        """Calculate completion rate for a specific period."""
        if not self.session:
            return 0.0

        period_start = datetime.now(timezone.utc) - timedelta(days=days)
        from sqlalchemy import select
        plans_query = await self.session.execute(
            select(DailyPlan).filter(
                and_(
                    DailyPlan.user_id == user_id,
                    DailyPlan.created_at >= period_start
                )
            )
        )
        plans = plans_query.scalars().all()

        if not plans:
            return 0.0

        total_tasks = sum(len(plan.tasks) for plan in plans)
        completed_tasks = sum(len(plan.completed_tasks) for plan in plans)

        if total_tasks > 0:
            return completed_tasks / total_tasks * 100
        else:
            return 0.0

    async def generate_progress_report(self, user_id: str) -> Dict[str, Any]:
        """Generate a comprehensive progress report."""
        if not self.session:
            async with self as agent:
                return await agent.generate_progress_report(user_id)

        metrics = await self.get_progress_metrics(user_id)
        goal_progress = await self.get_goal_progress(user_id)
        trends = await self.get_trend_analysis(user_id)

        return {
            'metrics': asdict(metrics),
            'goal_progress': [asdict(gp) for gp in goal_progress],
            'trends': asdict(trends),
            'generated_at': datetime.now(timezone.utc).isoformat(),
            'report_type': 'comprehensive_progress'
        }
