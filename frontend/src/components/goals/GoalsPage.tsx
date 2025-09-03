import React, { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { apiService } from '../../services/api';
import { PlusIcon, TargetIcon, EditIcon, TrashIcon } from 'lucide-react';
import toast from 'react-hot-toast';

const GoalsPage: React.FC = () => {
  const [isCreateModalOpen, setIsCreateModalOpen] = useState(false);
  const [editingGoal, setEditingGoal] = useState<any>(null);
  const queryClient = useQueryClient();

  // Fetch goals
  const { data: goals, isLoading } = useQuery({
    queryKey: ['goals'],
    queryFn: () => apiService.getGoals(),
  });

  // Create goal mutation
  const createGoalMutation = useMutation({
    mutationFn: apiService.createGoal,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['goals'] });
      setIsCreateModalOpen(false);
      toast.success('Goal created successfully!');
    },
    onError: (error: any) => {
      toast.error(error.message || 'Failed to create goal');
    },
  });

  // Update goal mutation
  const updateGoalMutation = useMutation({
    mutationFn: ({ id, data }: { id: string; data: any }) =>
      apiService.updateGoal(id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['goals'] });
      setEditingGoal(null);
      toast.success('Goal updated successfully!');
    },
    onError: (error: any) => {
      toast.error(error.message || 'Failed to update goal');
    },
  });

  // Delete goal mutation
  const deleteGoalMutation = useMutation({
    mutationFn: apiService.deleteGoal,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['goals'] });
      toast.success('Goal deleted successfully!');
    },
    onError: (error: any) => {
      toast.error(error.message || 'Failed to delete goal');
    },
  });

  const handleCreateGoal = (goalData: any) => {
    createGoalMutation.mutate(goalData);
  };

  const handleUpdateGoal = (goalData: any) => {
    if (editingGoal) {
      updateGoalMutation.mutate({ id: editingGoal.id, data: goalData });
    }
  };

  const handleDeleteGoal = (goalId: string) => {
    if (window.confirm('Are you sure you want to delete this goal?')) {
      deleteGoalMutation.mutate(goalId);
    }
  };

  const renderGoalsContent = () => {
    if (isLoading) {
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
          {goals.data.map((goal: any) => {
            const getPriorityColor = (priority: string) => {
              switch (priority) {
                case 'high':
                  return 'bg-red-100 text-red-800';
                case 'medium':
                  return 'bg-yellow-100 text-yellow-800';
                default:
                  return 'bg-green-100 text-green-800';
              }
            };

            const getStatusColor = (status: string) => {
              switch (status) {
                case 'completed':
                  return 'bg-green-100 text-green-800';
                case 'active':
                  return 'bg-blue-100 text-blue-800';
                default:
                  return 'bg-gray-100 text-gray-800';
              }
            };

            return (
              <div key={goal.id} className="card">
                <div className="flex items-start justify-between mb-4">
                  <div className="flex items-center">
                    <TargetIcon className="h-5 w-5 text-primary-600 mr-2" />
                    <h3 className="text-lg font-medium text-gray-900">{goal.title}</h3>
                  </div>
                  <div className="flex space-x-2">
                    <button
                      onClick={() => setEditingGoal(goal)}
                      className="text-gray-400 hover:text-gray-600"
                    >
                      <EditIcon className="h-4 w-4" />
                    </button>
                    <button
                      onClick={() => handleDeleteGoal(goal.id)}
                      className="text-gray-400 hover:text-red-600"
                    >
                      <TrashIcon className="h-4 w-4" />
                    </button>
                  </div>
                </div>

                <p className="text-gray-600 text-sm mb-4">{goal.description}</p>

                <div className="space-y-2">
                  <div className="flex justify-between text-sm">
                    <span className="text-gray-500">Progress</span>
                    <span className="font-medium">{goal.progress_percentage}%</span>
                  </div>
                  <div className="w-full bg-gray-200 rounded-full h-2">
                    <div
                      className="bg-primary-600 h-2 rounded-full transition-all duration-300"
                      style={{ width: `${goal.progress_percentage}%` }}
                    ></div>
                  </div>
                </div>

                <div className="flex justify-between items-center mt-4 pt-4 border-t border-gray-200">
                  <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getPriorityColor(goal.priority)}`}>
                    {goal.priority}
                  </span>
                  <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getStatusColor(goal.status)}`}>
                    {goal.status}
                  </span>
                </div>
              </div>
            );
          })}
        </div>
      );
    }

    return (
      <div className="text-center py-12">
        <TargetIcon className="mx-auto h-12 w-12 text-gray-400" />
        <h3 className="mt-2 text-sm font-medium text-gray-900">No goals yet</h3>
        <p className="mt-1 text-sm text-gray-500">
          Get started by creating your first goal.
        </p>
        <div className="mt-6">
          <button
            onClick={() => setIsCreateModalOpen(true)}
            className="btn btn-primary"
          >
            Create Goal
          </button>
        </div>
      </div>
    );
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Goals</h1>
          <p className="text-gray-600">Manage your personal goals and track progress</p>
        </div>
        <button
          onClick={() => setIsCreateModalOpen(true)}
          className="btn btn-primary flex items-center"
        >
          <PlusIcon className="h-4 w-4 mr-2" />
          Create Goal
        </button>
      </div>

      {/* Goals Content */}
      {renderGoalsContent()}

      {/* Create/Edit Goal Modal would go here */}
      {isCreateModalOpen && (
        <GoalModal
          isOpen={isCreateModalOpen}
          onClose={() => setIsCreateModalOpen(false)}
          onSubmit={handleCreateGoal}
          title="Create New Goal"
        />
      )}

      {editingGoal && (
        <GoalModal
          isOpen={!!editingGoal}
          onClose={() => setEditingGoal(null)}
          onSubmit={handleUpdateGoal}
          title="Edit Goal"
          initialData={editingGoal}
        />
      )}
    </div>
  );
};

// Goal Modal Component (simplified)
const GoalModal: React.FC<{
  isOpen: boolean;
  onClose: () => void;
  onSubmit: (data: any) => void;
  title: string;
  initialData?: any;
}> = ({ isOpen, onClose, onSubmit, title, initialData }) => {
  const [formData, setFormData] = useState({
    title: initialData?.title || '',
    description: initialData?.description || '',
    category: initialData?.category || '',
    priority: initialData?.priority || 'medium',
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSubmit(formData);
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 overflow-y-auto">
      <div className="flex items-center justify-center min-h-screen pt-4 px-4 pb-20 text-center sm:block sm:p-0">
        <button
          className="fixed inset-0 transition-opacity"
          onClick={onClose}
          type="button"
          aria-label="Close modal"
        >
          <div className="absolute inset-0 bg-gray-500 opacity-75"></div>
        </button>
        <div className="inline-block align-bottom bg-white rounded-lg text-left overflow-hidden shadow-xl transform transition-all sm:my-8 sm:align-middle sm:max-w-lg sm:w-full">
          <form onSubmit={handleSubmit}>
            <div className="bg-white px-4 pt-5 pb-4 sm:p-6 sm:pb-4">
              <h3 className="text-lg font-medium text-gray-900 mb-4">{title}</h3>
              <div className="space-y-4">
                <div>
                  <label htmlFor="goal-title" className="label">Title</label>
                  <input
                    id="goal-title"
                    type="text"
                    className="input"
                    value={formData.title}
                    onChange={(e) => setFormData(prev => ({ ...prev, title: e.target.value }))}
                    required
                  />
                </div>
                <div>
                  <label htmlFor="goal-description" className="label">Description</label>
                  <textarea
                    id="goal-description"
                    className="input"
                    rows={3}
                    value={formData.description}
                    onChange={(e) => setFormData(prev => ({ ...prev, description: e.target.value }))}
                  />
                </div>
                <div>
                  <label htmlFor="goal-category" className="label">Category</label>
                  <input
                    id="goal-category"
                    type="text"
                    className="input"
                    value={formData.category}
                    onChange={(e) => setFormData(prev => ({ ...prev, category: e.target.value }))}
                  />
                </div>
                <div>
                  <label htmlFor="goal-priority" className="label">Priority</label>
                  <select
                    id="goal-priority"
                    className="input"
                    value={formData.priority}
                    onChange={(e) => setFormData(prev => ({ ...prev, priority: e.target.value }))}
                  >
                    <option value="low">Low</option>
                    <option value="medium">Medium</option>
                    <option value="high">High</option>
                  </select>
                </div>
              </div>
            </div>
            <div className="bg-gray-50 px-4 py-3 sm:px-6 sm:flex sm:flex-row-reverse">
              <button type="submit" className="btn btn-primary mr-3">
                {initialData ? 'Update' : 'Create'}
              </button>
              <button type="button" onClick={onClose} className="btn btn-secondary">
                Cancel
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
};

export default GoalsPage;