import React, { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { apiService } from '../../services/api';
import {
  TrendingUpIcon,
  TargetIcon,
  AwardIcon,
  BarChart3Icon,
  ActivityIcon,
  CheckCircleIcon,
  ClockIcon,
} from 'lucide-react';

interface ProgressEntry {
  id: string;
  goal_id: string;
  progress_percentage: number;
  notes: string;
  created_at: string;
  goal_title: string;
  goal_category: string;
}

interface Achievement {
  id: string;
  title: string;
  description: string;
  icon: string;
  unlocked_at: string;
  goal_id?: string;
}

const ProgressChart: React.FC<{ data: ProgressEntry[] }> = ({ data }) => {
  if (data.length === 0) {
    return (
      <div className="text-center py-8">
        <BarChart3Icon className="h-12 w-12 text-gray-300 mx-auto mb-4" />
        <p className="text-gray-500">No progress data available yet</p>
      </div>
    );
  }

  // Simple progress visualization
  const recentEntries = data.slice(-5); // Last 5 entries

  return (
    <div className="space-y-4">
      {recentEntries.map((entry) => (
        <div key={entry.id} className="flex items-center space-x-4">
          <div className="flex-1">
            <div className="flex items-center justify-between mb-1">
              <span className="text-sm font-medium text-gray-900">
                {entry.goal_title}
              </span>
              <span className="text-sm text-gray-500">
                {entry.progress_percentage}%
              </span>
            </div>
            <div className="w-full bg-gray-200 rounded-full h-2">
              <div
                className="bg-blue-600 h-2 rounded-full transition-all duration-300"
                style={{ width: `${entry.progress_percentage}%` }}
              ></div>
            </div>
          </div>
          <div className="text-xs text-gray-500">
            {new Date(entry.created_at).toLocaleDateString()}
          </div>
        </div>
      ))}
    </div>
  );
};

const AchievementCard: React.FC<{ achievement: Achievement }> = ({ achievement }) => {
  return (
    <div className="card hover:shadow-md transition-shadow">
      <div className="flex items-center space-x-3">
        <div className="flex-shrink-0">
          <div className="w-10 h-10 bg-yellow-100 rounded-full flex items-center justify-center">
            <AwardIcon className="h-5 w-5 text-yellow-600" />
          </div>
        </div>
        <div className="flex-1">
          <h4 className="text-sm font-medium text-gray-900">{achievement.title}</h4>
          <p className="text-xs text-gray-600">{achievement.description}</p>
          <p className="text-xs text-gray-500 mt-1">
            Unlocked {new Date(achievement.unlocked_at).toLocaleDateString()}
          </p>
        </div>
      </div>
    </div>
  );
};

const ProgressPage: React.FC = () => {
  const [timeRange, setTimeRange] = useState<'week' | 'month' | 'year'>('month');

  const { data: progressData, isLoading: progressLoading } = useQuery({
    queryKey: ['progress'],
    queryFn: () => apiService.getProgress(),
  });

  const { data: goals, isLoading: goalsLoading } = useQuery({
    queryKey: ['goals'],
    queryFn: () => apiService.getGoals(),
  });

  // Calculate stats
  const totalGoals = goals?.data?.length || 0;
  const completedGoals = goals?.data?.filter((goal: any) => goal.status === 'completed').length || 0;
  const averageProgress = goals?.data && goals.data.length > 0
    ? Math.round(goals.data.reduce((sum: number, goal: any) => sum + goal.progress_percentage, 0) / goals.data.length)
    : 0;

  const recentProgress = progressData?.data || [];
  const recentAchievements: Achievement[] = []; // Placeholder for achievements

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Progress Tracking</h1>
          <p className="text-gray-600 mt-1">
            Track your goals progress and celebrate your achievements
          </p>
        </div>
        <div className="flex space-x-2">
          {(['week', 'month', 'year'] as const).map((range) => (
            <button
              key={range}
              onClick={() => setTimeRange(range)}
              className={`px-3 py-1 text-sm rounded-full transition-colors ${
                timeRange === range
                  ? 'bg-blue-100 text-blue-800'
                  : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
              }`}
            >
              {range.charAt(0).toUpperCase() + range.slice(1)}
            </button>
          ))}
        </div>
      </div>

      {/* Stats Overview */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <div className="card">
          <div className="flex items-center">
            <div className="p-2 bg-blue-100 rounded-lg">
              <TargetIcon className="h-6 w-6 text-blue-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Total Goals</p>
              <p className="text-2xl font-semibold text-gray-900">{totalGoals}</p>
            </div>
          </div>
        </div>

        <div className="card">
          <div className="flex items-center">
            <div className="p-2 bg-green-100 rounded-lg">
              <CheckCircleIcon className="h-6 w-6 text-green-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Completed</p>
              <p className="text-2xl font-semibold text-gray-900">{completedGoals}</p>
            </div>
          </div>
        </div>

        <div className="card">
          <div className="flex items-center">
            <div className="p-2 bg-purple-100 rounded-lg">
              <TrendingUpIcon className="h-6 w-6 text-purple-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Avg Progress</p>
              <p className="text-2xl font-semibold text-gray-900">{averageProgress}%</p>
            </div>
          </div>
        </div>

        <div className="card">
          <div className="flex items-center">
            <div className="p-2 bg-yellow-100 rounded-lg">
              <AwardIcon className="h-6 w-6 text-yellow-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Achievements</p>
              <p className="text-2xl font-semibold text-gray-900">0</p>
            </div>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Progress Chart */}
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-medium text-gray-900">Progress Overview</h3>
            <ActivityIcon className="h-5 w-5 text-gray-400" />
          </div>
          {progressLoading ? (
            <div className="space-y-4">
              {['progress-1', 'progress-2', 'progress-3'].map((key) => (
                <div key={key} className="animate-pulse">
                  <div className="h-4 bg-gray-200 rounded w-3/4 mb-2"></div>
                  <div className="h-2 bg-gray-200 rounded w-full"></div>
                </div>
              ))}
            </div>
          ) : (
            <ProgressChart data={recentProgress} />
          )}
        </div>

        {/* Recent Achievements */}
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-medium text-gray-900">Recent Achievements</h3>
            <AwardIcon className="h-5 w-5 text-gray-400" />
          </div>
          {recentAchievements.length > 0 ? (
            <div className="space-y-4">
              {recentAchievements.map((achievement: Achievement) => (
                <AchievementCard key={achievement.id} achievement={achievement} />
              ))}
            </div>
          ) : (
            <div className="text-center py-8">
              <AwardIcon className="h-12 w-12 text-gray-300 mx-auto mb-4" />
              <h4 className="text-lg font-medium text-gray-900 mb-2">No achievements yet</h4>
              <p className="text-gray-500 text-sm">
                Complete goals and make progress to unlock achievements!
              </p>
            </div>
          )}
        </div>
      </div>

      {/* Goals Progress List */}
      <div className="card">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-medium text-gray-900">Goals Progress</h3>
          <TargetIcon className="h-5 w-5 text-gray-400" />
        </div>
        {goalsLoading ? (
          <div className="space-y-4">
            {['goal-1', 'goal-2', 'goal-3'].map((key) => (
              <div key={key} className="animate-pulse">
                <div className="h-4 bg-gray-200 rounded w-3/4 mb-2"></div>
                <div className="h-2 bg-gray-200 rounded w-full mb-2"></div>
                <div className="h-3 bg-gray-200 rounded w-1/4"></div>
              </div>
            ))}
          </div>
        ) : (
          <>
            {goals?.data && goals.data.length > 0 ? (
              <div className="space-y-4">
                {goals.data.map((goal: any) => {
                  const getStatusClasses = (status: string) => {
                    if (status === 'completed') {
                      return 'bg-green-100 text-green-800';
                    } else if (status === 'active') {
                      return 'bg-blue-100 text-blue-800';
                    } else {
                      return 'bg-gray-100 text-gray-800';
                    }
                  };

                  return (
                    <div key={goal.id} className="flex items-center justify-between p-4 border border-gray-200 rounded-lg">
                      <div className="flex-1">
                        <div className="flex items-center space-x-2 mb-2">
                          <h4 className="text-sm font-medium text-gray-900">{goal.title}</h4>
                          <span className={`inline-flex items-center px-2 py-1 rounded-full text-xs font-medium ${getStatusClasses(goal.status)}`}>
                            {goal.status}
                          </span>
                        </div>
                        <div className="flex items-center space-x-4">
                          <div className="flex-1">
                            <div className="flex items-center justify-between mb-1">
                              <span className="text-xs text-gray-500">Progress</span>
                              <span className="text-xs text-gray-500">{goal.progress_percentage}%</span>
                            </div>
                            <div className="w-full bg-gray-200 rounded-full h-2">
                              <div
                                className="bg-blue-600 h-2 rounded-full transition-all duration-300"
                                style={{ width: `${goal.progress_percentage}%` }}
                              ></div>
                            </div>
                          </div>
                          {goal.deadline && (
                            <div className="flex items-center text-xs text-gray-500">
                              <ClockIcon className="h-3 w-3 mr-1" />
                              {new Date(goal.deadline).toLocaleDateString()}
                            </div>
                          )}
                        </div>
                      </div>
                    </div>
                  );
                })}
              </div>
            ) : (
              <div className="text-center py-8">
                <TargetIcon className="h-12 w-12 text-gray-300 mx-auto mb-4" />
                <h4 className="text-lg font-medium text-gray-900 mb-2">No goals yet</h4>
                <p className="text-gray-500 text-sm">
                  Create your first goal to start tracking progress!
                </p>
              </div>
            )}
          </>
        )}
      </div>
    </div>
  );
};

export default ProgressPage;