import React, { useState, useEffect } from "react";
import { useQuery } from "@tanstack/react-query";
import { useNavigate } from "react-router-dom";
import { apiService } from "../../services/api";
import { useAuth } from "../../hooks/useAuth";
import {
  TargetIcon,
  BellIcon,
  TrendingUpIcon,
  MessageCircleIcon,
  CalendarIcon,
  CheckCircleIcon,
  SparklesIcon,
  ClockIcon,
  ZapIcon,
  HeartIcon,
  StarIcon,
} from "lucide-react";

// Animated Counter Component
const AnimatedCounter: React.FC<{ value: number; duration?: number }> = ({ 
  value, 
  duration = 2000 
}) => {
  const [count, setCount] = useState(0);

  useEffect(() => {
    let startTime: number;
    const animate = (currentTime: number) => {
      if (!startTime) startTime = currentTime;
      const progress = Math.min((currentTime - startTime) / duration, 1);
      
      // Easing function for smooth animation
      const easeOutQuart = 1 - Math.pow(1 - progress, 4);
      setCount(Math.floor(easeOutQuart * value));
      
      if (progress < 1) {
        requestAnimationFrame(animate);
      }
    };
    requestAnimationFrame(animate);
  }, [value, duration]);

  return <span>{count}</span>;
};

// Enhanced Stat Card with Hover Effects
const StatCard: React.FC<{
  title: string;
  value: number;
  icon: React.ComponentType<{ className?: string }>;
  color: string;
  gradient: string;
  delay?: number;
}> = ({ title, value, icon: Icon, color, gradient, delay = 0 }) => {
  const [isHovered, setIsHovered] = useState(false);
  const [isVisible, setIsVisible] = useState(false);

  useEffect(() => {
    const timer = setTimeout(() => setIsVisible(true), delay);
    return () => clearTimeout(timer);
  }, [delay]);

  return (
    <button
      className={`card transform transition-all duration-500 hover:scale-105 hover:shadow-xl cursor-pointer w-full text-left ${
        isVisible ? 'opacity-100 translate-y-0' : 'opacity-0 translate-y-4'
      }`}
      onMouseEnter={() => setIsHovered(true)}
      onMouseLeave={() => setIsHovered(false)}
      style={{ transitionDelay: `${delay}ms` }}
      aria-label={`${title}: ${value}`}
    >
      <div className="flex items-center justify-between">
        <div className="flex items-center">
          <div className={`p-3 rounded-xl ${gradient} transform transition-transform duration-300 ${
            isHovered ? 'scale-110 rotate-12' : ''
          }`}>
            <Icon className="h-6 w-6 text-white" />
          </div>
          <div className="ml-4">
            <p className="text-sm font-medium text-gray-600">{title}</p>
            <p className="text-3xl font-bold text-gray-900">
              <AnimatedCounter value={value} />
            </p>
          </div>
        </div>
        {isHovered && (
          <div className="text-right">
            <SparklesIcon className="h-5 w-5 text-yellow-500 animate-pulse" />
          </div>
        )}
      </div>
      
      {/* Progress bar animation */}
      <div className="mt-4">
        <div className="w-full bg-gray-200 rounded-full h-1 overflow-hidden">
          <div
            className={`h-full ${color.replace('bg-', 'bg-')} transition-all duration-1000 ease-out`}
            style={{ 
              width: isVisible ? '100%' : '0%',
              transitionDelay: `${delay + 500}ms`
            }}
          ></div>
        </div>
      </div>
    </button>
  );
};

// Interactive Goal Card
const GoalCard: React.FC<{ goal: any; index: number }> = ({ goal, index }) => {
  const [isHovered, setIsHovered] = useState(false);
  const [isVisible, setIsVisible] = useState(false);

  useEffect(() => {
    const timer = setTimeout(() => setIsVisible(true), index * 100);
    return () => clearTimeout(timer);
  }, [index]);

  const getPriorityColor = (priority: string) => {
    switch (priority) {
      case 'high': return 'border-red-300 bg-red-50';
      case 'medium': return 'border-yellow-300 bg-yellow-50';
      default: return 'border-green-300 bg-green-50';
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'completed': return <CheckCircleIcon className="h-5 w-5 text-green-600" />;
      case 'active': return <ZapIcon className="h-5 w-5 text-blue-600" />;
      default: return <ClockIcon className="h-5 w-5 text-gray-600" />;
    }
  };

  return (
    <button
      className={`card border-l-4 ${getPriorityColor(goal.priority)} transform transition-all duration-500 hover:scale-102 hover:shadow-lg w-full text-left ${
        isVisible ? 'opacity-100 translate-y-0' : 'opacity-0 translate-y-4'
      }`}
      onMouseEnter={() => setIsHovered(true)}
      onMouseLeave={() => setIsHovered(false)}
      style={{ transitionDelay: `${index * 100}ms` }}
      aria-label={`Goal: ${goal.title}, Progress: ${goal.progress_percentage}%`}
    >
      <div className="flex items-start justify-between mb-3">
        <div className="flex items-center">
          <TargetIcon className={`h-5 w-5 mr-2 transition-colors duration-300 ${
            isHovered ? 'text-blue-600' : 'text-gray-600'
          }`} />
          <h3 className="text-lg font-semibold text-gray-900">{goal.title}</h3>
        </div>
        {getStatusIcon(goal.status)}
      </div>

      <p className="text-gray-600 text-sm mb-4 line-clamp-2">{goal.description}</p>

      <div className="space-y-3">
        <div className="flex justify-between items-center text-sm">
          <span className="text-gray-500">Progress</span>
          <span className="font-semibold text-gray-900">
            <AnimatedCounter value={goal.progress_percentage} duration={1500} />%
          </span>
        </div>
        
        <div className="relative">
          <div className="w-full bg-gray-200 rounded-full h-3 overflow-hidden">
            <div
              className="h-full bg-gradient-to-r from-blue-500 to-purple-600 rounded-full transition-all duration-1500 ease-out relative"
              style={{ width: isVisible ? `${goal.progress_percentage}%` : '0%' }}
            >
              <div className="absolute inset-0 bg-white opacity-30 animate-pulse"></div>
            </div>
          </div>
          
          {/* Animated milestone markers */}
          {[25, 50, 75, 100].map((milestone) => (
            <div
              key={milestone}
              className={`absolute top-0 w-1 h-3 bg-white border border-gray-300 rounded-sm transition-opacity duration-500 ${
                goal.progress_percentage >= milestone ? 'opacity-100' : 'opacity-0'
              }`}
              style={{ left: `${milestone}%`, transform: 'translateX(-50%)' }}
            ></div>
          ))}
        </div>
      </div>

      <div className="flex justify-between items-center mt-4 pt-3 border-t border-gray-100">
        <span className="text-xs text-gray-500">{goal.category}</span>
                <div className="flex items-center space-x-1">
          {[...Array(5)].map((_, i) => (
            <StarIcon
              key={`star-${goal.id}-${i}`}
              className={`h-4 w-4 transition-colors duration-300 ${
                i < Math.floor(goal.progress_percentage / 20)
                  ? 'text-yellow-400 fill-current'
                  : 'text-gray-300'
              }`}
            />
          ))}
        </div>
      </div>

      {isHovered && (
        <div className="absolute top-2 right-2 bg-white rounded-full p-2 shadow-lg animate-bounce">
          <HeartIcon className="h-4 w-4 text-red-500" />
        </div>
      )}
    </button>
  );
};

// Interactive Reminder Card
const ReminderCard: React.FC<{ reminder: any; index: number }> = ({ reminder, index }) => {
  const [isVisible, setIsVisible] = useState(false);

  useEffect(() => {
    const timer = setTimeout(() => setIsVisible(true), index * 150);
    return () => clearTimeout(timer);
  }, [index]);

  const getPlatformColor = (platform: string) => {
    switch (platform) {
      case 'telegram': return 'bg-blue-100 text-blue-800 border-blue-200';
      case 'whatsapp': return 'bg-green-100 text-green-800 border-green-200';
      default: return 'bg-gray-100 text-gray-800 border-gray-200';
    }
  };

  const getPlatformIcon = (platform: string) => {
    switch (platform) {
      case 'telegram': return '📱';
      case 'whatsapp': return '💬';
      default: return '📧';
    }
  };

  return (
    <div
      className={`flex items-center space-x-3 p-4 bg-white rounded-lg border border-gray-200 hover:border-blue-300 hover:shadow-md transition-all duration-300 transform hover:scale-102 ${
        isVisible ? 'opacity-100 translate-x-0' : 'opacity-0 -translate-x-4'
      }`}
      style={{ transitionDelay: `${index * 150}ms` }}
    >
      <div className="flex-shrink-0">
        <div className="w-10 h-10 bg-gradient-to-br from-blue-500 to-purple-600 rounded-full flex items-center justify-center text-white font-semibold animate-pulse">
          {getPlatformIcon(reminder.platform)}
        </div>
      </div>
      
      <div className="flex-1 min-w-0">
        <p className="text-sm font-medium text-gray-900 truncate">
          {reminder.title}
        </p>
        <p className="text-xs text-gray-500 flex items-center">
          <CalendarIcon className="h-3 w-3 mr-1" />
          {new Date(reminder.scheduled_time).toLocaleString()}
        </p>
      </div>
      
      <div className="flex-shrink-0">
        <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border ${getPlatformColor(reminder.platform)}`}>
          {reminder.platform}
        </span>
      </div>
    </div>
  );
};

// Quick Action Button with Animation
const QuickActionButton: React.FC<{
  icon: React.ComponentType<{ className?: string }>;
  label: string;
  onClick: () => void;
  color: string;
  delay?: number;
}> = ({ icon: Icon, label, onClick, color, delay = 0 }) => {
  const [isHovered, setIsHovered] = useState(false);
  const [isVisible, setIsVisible] = useState(false);

  useEffect(() => {
    const timer = setTimeout(() => setIsVisible(true), delay);
    return () => clearTimeout(timer);
  }, [delay]);

  return (
    <button
      onClick={onClick}
      onMouseEnter={() => setIsHovered(true)}
      onMouseLeave={() => setIsHovered(false)}
      className={`group relative flex items-center justify-center p-4 rounded-xl ${color} text-white font-medium transition-all duration-300 transform hover:scale-110 hover:shadow-xl ${
        isVisible ? 'opacity-100 translate-y-0' : 'opacity-0 translate-y-4'
      }`}
      style={{ transitionDelay: `${delay}ms` }}
    >
      <Icon className={`h-6 w-6 mr-3 transition-transform duration-300 ${
        isHovered ? 'scale-125 rotate-12' : ''
      }`} />
      <span className="transition-transform duration-300 group-hover:scale-105">
        {label}
      </span>
      
      {isHovered && (
        <div className="absolute -top-2 -right-2 bg-yellow-400 rounded-full p-1 animate-bounce">
          <SparklesIcon className="h-3 w-3 text-yellow-800" />
        </div>
      )}
    </button>
  );
};

const Dashboard: React.FC = () => {
  const { user } = useAuth();
  const navigate = useNavigate();

  const { data: stats } = useQuery({
    queryKey: ['dashboard-stats'],
    queryFn: async () => {
      return {
        total_goals: 5,
        active_goals: 3,
        completed_goals: 2,
        total_reminders: 12,
        pending_reminders: 4,
        recent_progress: [],
        upcoming_reminders: [],
        achievements: [],
      };
    },
  });

  const { data: goals, isLoading: goalsLoading } = useQuery({
    queryKey: ['goals', { limit: 3 }],
    queryFn: () => apiService.getGoals({ status: 'active' }),
  });

  const { data: reminders, isLoading: remindersLoading } = useQuery({
    queryKey: ['reminders', { limit: 5 }],
    queryFn: () => apiService.getReminders({ status: 'pending' }),
  });

  const renderGoalsContent = () => {
    if (goalsLoading) {
      return (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {['goal-1', 'goal-2', 'goal-3'].map((key) => (
            <div key={key} className="card animate-pulse">
              <div className="h-4 bg-gray-200 rounded w-3/4 mb-2"></div>
              <div className="h-3 bg-gray-200 rounded w-1/2 mb-4"></div>
              <div className="h-2 bg-gray-200 rounded"></div>
            </div>
          ))}
        </div>
      );
    }

    if (goals?.data && goals.data.length > 0) {
      return (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {goals.data.slice(0, 3).map((goal: any, index: number) => (
            <GoalCard key={goal.id || `goal-${index}`} goal={goal} index={index} />
          ))}
        </div>
      );
    }

    return <p className="text-gray-500 text-sm">No active goals yet.</p>;
  };

  const renderRemindersContent = () => {
    if (remindersLoading) {
      return (
        <div className="space-y-3">
          {['reminder-1', 'reminder-2', 'reminder-3'].map((key) => (
            <div key={key} className="animate-pulse">
              <div className="h-4 bg-gray-200 rounded w-3/4 mb-2"></div>
              <div className="h-3 bg-gray-200 rounded w-1/2"></div>
            </div>
          ))}
        </div>
      );
    }

    if (reminders?.data && reminders.data.length > 0) {
      return (
        <div className="space-y-3">
          {reminders.data.slice(0, 3).map((reminder: any, index: number) => (
            <ReminderCard key={reminder.id || `reminder-${index}`} reminder={reminder} index={index} />
          ))}
        </div>
      );
    }

    return <p className="text-gray-500 text-sm">No upcoming reminders.</p>;
  };

  return (
    <div className="space-y-6">
      <div className="card">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">
              Welcome back, {user?.name || 'User'}! 👋
            </h1>
            <p className="text-gray-600 mt-1">
              Here's your progress overview for today.
            </p>
          </div>
          <div className="text-right">
            <p className="text-sm text-gray-500">
              {new Date().toLocaleDateString('en-US', {
                weekday: 'long',
                year: 'numeric',
                month: 'long',
                day: 'numeric',
              })}
            </p>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <StatCard
          title="Active Goals"
          value={stats?.active_goals || 0}
          icon={TargetIcon}
          color="bg-blue-500"
          gradient="bg-gradient-to-br from-blue-500 to-blue-600"
          delay={0}
        />
        <StatCard
          title="Completed Goals"
          value={stats?.completed_goals || 0}
          icon={CheckCircleIcon}
          color="bg-green-500"
          gradient="bg-gradient-to-br from-green-500 to-green-600"
          delay={200}
        />
        <StatCard
          title="Pending Reminders"
          value={stats?.pending_reminders || 0}
          icon={BellIcon}
          color="bg-yellow-500"
          gradient="bg-gradient-to-br from-yellow-500 to-yellow-600"
          delay={400}
        />
        <StatCard
          title="Progress Updates"
          value={stats?.recent_progress?.length || 0}
          icon={TrendingUpIcon}
          color="bg-purple-500"
          gradient="bg-gradient-to-br from-purple-500 to-purple-600"
          delay={600}
        />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-medium text-gray-900">Active Goals</h3>
            <TargetIcon className="h-5 w-5 text-gray-400" />
          </div>
          {renderGoalsContent()}
        </div>

        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-medium text-gray-900">Upcoming Reminders</h3>
            <BellIcon className="h-5 w-5 text-gray-400" />
          </div>
          {renderRemindersContent()}
        </div>
      </div>

      <div className="card">
        <h3 className="text-lg font-medium text-gray-900 mb-4">Quick Actions</h3>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <QuickActionButton
            icon={TargetIcon}
            label="Create Goal"
            onClick={() => navigate('/goals')}
            color="bg-gradient-to-r from-blue-500 to-blue-600 hover:from-blue-600 hover:to-blue-700"
            delay={0}
          />
          <QuickActionButton
            icon={BellIcon}
            label="Set Reminder"
            onClick={() => navigate('/reminders')}
            color="bg-gradient-to-r from-green-500 to-green-600 hover:from-green-600 hover:to-green-700"
            delay={200}
          />
          <QuickActionButton
            icon={MessageCircleIcon}
            label="Chat with AI"
            onClick={() => navigate('/chat')}
            color="bg-gradient-to-r from-purple-500 to-purple-600 hover:from-purple-600 hover:to-purple-700"
            delay={400}
          />
          <QuickActionButton
            icon={TrendingUpIcon}
            label="View Progress"
            onClick={() => navigate('/progress')}
            color="bg-gradient-to-r from-orange-500 to-orange-600 hover:from-orange-600 hover:to-orange-700"
            delay={600}
          />
        </div>
      </div>
    </div>
  );
};

export default Dashboard;