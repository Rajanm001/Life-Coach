// API Response Types
export interface ApiResponse<T = any> {
  data?: T;
  message?: string;
  error?: string;
}

// User Types
export interface User {
  id: string;
  email: string;
  name: string;
  telegram_id?: string;
  phone_number?: string;
  created_at: string;
  updated_at: string;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface RegisterRequest {
  email: string;
  password: string;
  name: string;
  phone_number: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: User;
}

// Goal Types
export interface Goal {
  id: string;
  user_id: string;
  title: string;
  description: string;
  category: string;
  priority: 'low' | 'medium' | 'high';
  status: 'active' | 'completed' | 'paused';
  target_date?: string;
  progress_percentage: number;
  created_at: string;
  updated_at: string;
}

export interface CreateGoalRequest {
  title: string;
  description: string;
  category: string;
  priority: 'low' | 'medium' | 'high';
  target_date?: string;
}

export interface DailyPlan {
  id: string;
  goal_id: string;
  date: string;
  tasks: string[];
  completed_tasks: string[];
  notes?: string;
}

// Progress Types
export interface ProgressEntry {
  id: string;
  user_id: string;
  goal_id?: string;
  title: string;
  description: string;
  progress_percentage: number;
  category: string;
  date: string;
  created_at: string;
}

export interface Achievement {
  id: string;
  user_id: string;
  title: string;
  description: string;
  category: string;
  unlocked_at: string;
  icon?: string;
}

// Reminder Types
export interface Reminder {
  id: string;
  user_id: string;
  title: string;
  message: string;
  type: string;
  status: 'pending' | 'sent' | 'failed';
  scheduled_time: string;
  platform: 'telegram' | 'whatsapp' | 'email';
  created_at: string;
  sent_at?: string;
}

export interface CreateReminderRequest {
  title: string;
  message: string;
  scheduled_time: string;
  platform: 'telegram' | 'whatsapp' | 'email';
  type?: string;
}

// Chat Types
export interface ChatMessage {
  id: string;
  user_id: string;
  message: string;
  response: string;
  timestamp: string;
  message_type: 'user' | 'system' | 'agent';
}

export interface ChatRequest {
  message: string;
  context?: Record<string, any>;
}

// Notification Types
export interface Notification {
  id: string;
  user_id: string;
  title: string;
  message: string;
  type: string;
  platform: string;
  status: 'pending' | 'sent' | 'failed';
  scheduled_time?: string;
  sent_at?: string;
  created_at: string;
}

// Dashboard Types
export interface DashboardStats {
  total_goals: number;
  active_goals: number;
  completed_goals: number;
  total_reminders: number;
  pending_reminders: number;
  recent_progress: ProgressEntry[];
  upcoming_reminders: Reminder[];
  achievements: Achievement[];
}

// Form Types
export interface FormField {
  name: string;
  label: string;
  type: 'text' | 'email' | 'password' | 'textarea' | 'select' | 'date' | 'number';
  required?: boolean;
  placeholder?: string;
  options?: { value: string; label: string }[];
  validation?: {
    minLength?: number;
    maxLength?: number;
    pattern?: RegExp;
    custom?: (value: any) => string | null;
  };
}

// Component Props Types
export interface BaseComponentProps {
  className?: string;
  children?: React.ReactNode;
}

export interface ModalProps extends BaseComponentProps {
  isOpen: boolean;
  onClose: () => void;
  title?: string;
}

export interface TableColumn<T = any> {
  key: keyof T;
  header: string;
  render?: (value: any, item: T) => React.ReactNode;
  sortable?: boolean;
  width?: string;
}