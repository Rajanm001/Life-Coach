import React, { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { apiService } from '../../services/api';
import {
  BellIcon,
  PlusIcon,
  CalendarIcon,
  ClockIcon,
  TrashIcon,
  EditIcon,
} from 'lucide-react';
import toast from 'react-hot-toast';

interface Reminder {
  id: string;
  title: string;
  message: string;
  scheduled_time: string;
  platform: 'telegram' | 'whatsapp' | 'email';
  status: 'pending' | 'sent' | 'failed';
  user_id: string;
  created_at: string;
  updated_at: string;
}

const ReminderCard: React.FC<{
  reminder: Reminder;
  onEdit: (reminder: Reminder) => void;
  onDelete: (id: string) => void;
}> = ({ reminder, onEdit, onDelete }) => {
  const getPlatformColor = (platform: string) => {
    switch (platform) {
      case 'telegram':
        return 'bg-blue-100 text-blue-800';
      case 'whatsapp':
        return 'bg-green-100 text-green-800';
      case 'email':
        return 'bg-purple-100 text-purple-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'sent':
        return 'bg-green-100 text-green-800';
      case 'failed':
        return 'bg-red-100 text-red-800';
      default:
        return 'bg-yellow-100 text-yellow-800';
    }
  };

  const scheduledDate = new Date(reminder.scheduled_time);
  const isPast = scheduledDate < new Date();

  return (
    <div className="card hover:shadow-md transition-shadow">
      <div className="flex items-start justify-between">
        <div className="flex-1">
          <div className="flex items-center space-x-2 mb-2">
            <h3 className="text-lg font-medium text-gray-900">{reminder.title}</h3>
            <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getPlatformColor(reminder.platform)}`}>
              {reminder.platform}
            </span>
            <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getStatusColor(reminder.status)}`}>
              {reminder.status}
            </span>
          </div>

          <p className="text-gray-600 mb-3">{reminder.message}</p>

          <div className="flex items-center space-x-4 text-sm text-gray-500">
            <div className="flex items-center">
              <CalendarIcon className="h-4 w-4 mr-1" />
              {scheduledDate.toLocaleDateString()}
            </div>
            <div className="flex items-center">
              <ClockIcon className="h-4 w-4 mr-1" />
              {scheduledDate.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
            </div>
            {isPast && reminder.status === 'pending' && (
              <span className="text-red-500 font-medium">Overdue</span>
            )}
          </div>
        </div>

        <div className="flex items-center space-x-2 ml-4">
          <button
            onClick={() => onEdit(reminder)}
            className="p-2 text-gray-400 hover:text-blue-600 hover:bg-blue-50 rounded-lg transition-colors"
            title="Edit reminder"
          >
            <EditIcon className="h-4 w-4" />
          </button>
          <button
            onClick={() => onDelete(reminder.id)}
            className="p-2 text-gray-400 hover:text-red-600 hover:bg-red-50 rounded-lg transition-colors"
            title="Delete reminder"
          >
            <TrashIcon className="h-4 w-4" />
          </button>
        </div>
      </div>
    </div>
  );
};

const ReminderForm: React.FC<{
  reminder?: Reminder;
  onClose: () => void;
  onSave: () => void;
}> = ({ reminder, onClose, onSave }) => {
  const [formData, setFormData] = useState({
    title: reminder?.title || '',
    message: reminder?.message || '',
    scheduled_time: reminder?.scheduled_time
      ? new Date(reminder.scheduled_time).toISOString().slice(0, 16)
      : '',
    platform: reminder?.platform || 'telegram',
  });

  const queryClient = useQueryClient();

  const createMutation = useMutation({
    mutationFn: (data: typeof formData) =>
      apiService.createReminder({
        ...data,
        scheduled_time: new Date(data.scheduled_time).toISOString(),
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['reminders'] });
      toast.success('Reminder created successfully!');
      onSave();
    },
    onError: (error: any) => {
      toast.error(error.message || 'Failed to create reminder');
    },
  });

  const updateMutation = useMutation({
    mutationFn: (data: typeof formData) =>
      apiService.updateReminder(reminder!.id, {
        ...data,
        scheduled_time: new Date(data.scheduled_time).toISOString(),
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['reminders'] });
      toast.success('Reminder updated successfully!');
      onSave();
    },
    onError: (error: any) => {
      toast.error(error.message || 'Failed to update reminder');
    },
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (reminder) {
      updateMutation.mutate(formData);
    } else {
      createMutation.mutate(formData);
    }
  };

  const isLoading = createMutation.isPending || updateMutation.isPending;

  const getButtonText = () => {
    if (isLoading) return 'Saving...';
    return reminder ? 'Update' : 'Create';
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg p-6 w-full max-w-md mx-4">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-semibold text-gray-900">
            {reminder ? 'Edit Reminder' : 'Create New Reminder'}
          </h2>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-gray-600"
          >
            ×
          </button>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label htmlFor="title" className="block text-sm font-medium text-gray-700 mb-1">
              Title
            </label>
            <input
              id="title"
              type="text"
              value={formData.title}
              onChange={(e) => setFormData({ ...formData, title: e.target.value })}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              placeholder="Reminder title"
              required
            />
          </div>

          <div>
            <label htmlFor="message" className="block text-sm font-medium text-gray-700 mb-1">
              Message
            </label>
            <textarea
              id="message"
              value={formData.message}
              onChange={(e) => setFormData({ ...formData, message: e.target.value })}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              rows={3}
              placeholder="Reminder message"
              required
            />
          </div>

          <div>
            <label htmlFor="scheduled_time" className="block text-sm font-medium text-gray-700 mb-1">
              Scheduled Time
            </label>
            <input
              id="scheduled_time"
              type="datetime-local"
              value={formData.scheduled_time}
              onChange={(e) => setFormData({ ...formData, scheduled_time: e.target.value })}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              required
            />
          </div>

          <div>
            <label htmlFor="platform" className="block text-sm font-medium text-gray-700 mb-1">
              Platform
            </label>
            <select
              id="platform"
              value={formData.platform}
              onChange={(e) => setFormData({ ...formData, platform: e.target.value as any })}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            >
              <option value="telegram">Telegram</option>
              <option value="whatsapp">WhatsApp</option>
              <option value="email">Email</option>
            </select>
          </div>

          <div className="flex space-x-3 pt-4">
            <button
              type="button"
              onClick={onClose}
              className="flex-1 px-4 py-2 text-gray-700 bg-gray-100 hover:bg-gray-200 rounded-lg transition-colors"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={isLoading}
              className="flex-1 px-4 py-2 text-white bg-blue-600 hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed rounded-lg transition-colors"
            >
              {getButtonText()}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

const RemindersPage: React.FC = () => {
  const [showForm, setShowForm] = useState(false);
  const [editingReminder, setEditingReminder] = useState<Reminder | undefined>();
  const [filter, setFilter] = useState<'all' | 'pending' | 'sent' | 'failed'>('all');

  const queryClient = useQueryClient();

  const { data: reminders, isLoading } = useQuery({
    queryKey: ['reminders'],
    queryFn: () => apiService.getReminders({ status: filter === 'all' ? undefined : filter }),
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => apiService.deleteReminder(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['reminders'] });
      toast.success('Reminder deleted successfully!');
    },
    onError: (error: any) => {
      toast.error(error.message || 'Failed to delete reminder');
    },
  });

  const handleEdit = (reminder: Reminder) => {
    setEditingReminder(reminder);
    setShowForm(true);
  };

  const handleDelete = (id: string) => {
    if (window.confirm('Are you sure you want to delete this reminder?')) {
      deleteMutation.mutate(id);
    }
  };

  const handleFormClose = () => {
    setShowForm(false);
    setEditingReminder(undefined);
  };

  const handleFormSave = () => {
    setShowForm(false);
    setEditingReminder(undefined);
  };

  const filteredReminders = reminders?.data || [];

  const renderRemindersContent = () => {
    if (isLoading) {
      return (
        <div className="space-y-4">
          {['loading-1', 'loading-2', 'loading-3'].map((key) => (
            <div key={key} className="animate-pulse">
              <div className="h-4 bg-gray-200 rounded w-3/4 mb-2"></div>
              <div className="h-3 bg-gray-200 rounded w-1/2 mb-2"></div>
              <div className="h-3 bg-gray-200 rounded w-1/4"></div>
            </div>
          ))}
        </div>
      );
    }

    if (filteredReminders.length > 0) {
      return (
        <div className="space-y-4">
          {filteredReminders.map((reminder: Reminder) => (
            <ReminderCard
              key={reminder.id}
              reminder={reminder}
              onEdit={handleEdit}
              onDelete={handleDelete}
            />
          ))}
        </div>
      );
    }

    return (
      <div className="text-center py-8">
        <BellIcon className="h-12 w-12 text-gray-300 mx-auto mb-4" />
        <h3 className="text-lg font-medium text-gray-900 mb-2">No reminders found</h3>
        <p className="text-gray-500 mb-4">
          {filter === 'all'
            ? "You haven't created any reminders yet."
            : `No ${filter} reminders found.`
          }
        </p>
        <button
          onClick={() => setShowForm(true)}
          className="btn btn-primary"
        >
          Create Your First Reminder
        </button>
      </div>
    );
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Reminders</h1>
          <p className="text-gray-600 mt-1">
            Manage your scheduled reminders and notifications
          </p>
        </div>
        <button
          onClick={() => setShowForm(true)}
          className="btn btn-primary flex items-center"
        >
          <PlusIcon className="h-4 w-4 mr-2" />
          Create Reminder
        </button>
      </div>

      <div className="card">
        <div className="flex items-center space-x-4 mb-4">
          <BellIcon className="h-5 w-5 text-gray-400" />
          <div className="flex space-x-2">
            {(['all', 'pending', 'sent', 'failed'] as const).map((status) => (
              <button
                key={status}
                onClick={() => setFilter(status)}
                className={`px-3 py-1 text-sm rounded-full transition-colors ${
                  filter === status
                    ? 'bg-blue-100 text-blue-800'
                    : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
                }`}
              >
                {status.charAt(0).toUpperCase() + status.slice(1)}
              </button>
            ))}
          </div>
        </div>

        {renderRemindersContent()}
      </div>

      {showForm && (
        <ReminderForm
          reminder={editingReminder}
          onClose={handleFormClose}
          onSave={handleFormSave}
        />
      )}
    </div>
  );
};

export default RemindersPage;