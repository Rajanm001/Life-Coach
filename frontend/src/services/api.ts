import axios, { type AxiosInstance, type AxiosResponse } from 'axios';
import type { ApiResponse, User, AuthResponse, LoginRequest, RegisterRequest } from '../types';

class ApiService {
  private readonly api: AxiosInstance;

  constructor() {
    this.api = axios.create({
      baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
      timeout: 10000,
      headers: {
        'Content-Type': 'application/json',
      },
    });

    // Request interceptor to add auth token
    this.api.interceptors.request.use(
      (config) => {
        const token = localStorage.getItem('access_token');
        if (token) {
          config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
      },
      (error) => {
        return Promise.reject(new Error(error.message || 'Request failed'));
      }
    );

    // Response interceptor to handle errors
    this.api.interceptors.response.use(
      (response: AxiosResponse) => response,
      (error) => {
        if (error.response?.status === 401) {
          // Token expired or invalid
          localStorage.removeItem('access_token');
          localStorage.removeItem('user');
          window.location.href = '/login';
        }
        return Promise.reject(new Error(error.message || 'Request failed'));
      }
    );
  }

  // Generic request methods
  private async request<T>(
    method: 'get' | 'post' | 'put' | 'delete' | 'patch',
    url: string,
    data?: any,
    params?: any
  ): Promise<ApiResponse<T>> {
    try {
      const response = await this.api.request({
        method,
        url,
        data,
        params,
      });

      return {
        data: response.data,
        message: response.data.message,
      };
    } catch (error: any) {
      console.error(`API ${method.toUpperCase()} ${url} error:`, error);

      return {
        error: error.response?.data?.detail ||
               error.response?.data?.message ||
               error.message ||
               'An unexpected error occurred',
      };
    }
  }

  // Auth methods
  async login(credentials: LoginRequest): Promise<ApiResponse<AuthResponse>> {
    try {
      // For login, we need to send form data instead of JSON
      const formData = new URLSearchParams();
      formData.append('username', credentials.email); // Backend expects 'username'
      formData.append('password', credentials.password);

      const response = await this.api.post('/api/v1/auth/login', formData, {
        headers: {
          'Content-Type': 'application/x-www-form-urlencoded',
        },
      });

      if (response.data) {
        localStorage.setItem('access_token', response.data.access_token);
        localStorage.setItem('token_type', response.data.token_type);
        // Note: Backend login doesn't return user data, so we don't set user here
      }

      return {
        data: response.data,
        message: 'Login successful',
      };
    } catch (error: any) {
      console.error('Login error:', error);

      return {
        error: error.response?.data?.detail ||
               error.response?.data?.message ||
               error.message ||
               'Login failed',
      };
    }
  }

  async register(userData: RegisterRequest): Promise<ApiResponse<AuthResponse>> {
    const response = await this.request<AuthResponse>('post', '/api/v1/auth/register', userData);

    if (response.data) {
      localStorage.setItem('access_token', response.data.access_token);
      localStorage.setItem('user', JSON.stringify(response.data.user));
    }

    return response;
  }

  async logout(): Promise<void> {
    localStorage.removeItem('access_token');
    localStorage.removeItem('user');
  }

  async getCurrentUser(): Promise<ApiResponse<User>> {
    return this.request<User>('get', '/api/v1/me');
  }

  // Health check
  async healthCheck(): Promise<ApiResponse<{ status: string; version: string }>> {
    return this.request<{ status: string; version: string }>('get', '/api/v1/health');
  }

  // Goals
  async getGoals(params?: { status?: string; category?: string }): Promise<ApiResponse<any[]>> {
    return this.request<any[]>('get', '/api/v1/goals', undefined, params);
  }

  async createGoal(goalData: any): Promise<ApiResponse<any>> {
    return this.request<any>('post', '/api/v1/goals', goalData);
  }

  async updateGoal(goalId: string, goalData: any): Promise<ApiResponse<any>> {
    return this.request<any>('put', `/api/v1/goals/${goalId}`, goalData);
  }

  async deleteGoal(goalId: string): Promise<ApiResponse<void>> {
    return this.request<void>('delete', `/api/v1/goals/${goalId}`);
  }

  // Reminders
  async getReminders(params?: { status?: string; platform?: string }): Promise<ApiResponse<any[]>> {
    return this.request<any[]>('get', '/api/v1/reminders', undefined, params);
  }

  async createReminder(reminderData: any): Promise<ApiResponse<any>> {
    return this.request<any>('post', '/api/v1/reminders', reminderData);
  }

  async updateReminder(reminderId: string, reminderData: any): Promise<ApiResponse<any>> {
    return this.request<any>('put', `/api/v1/reminders/${reminderId}`, reminderData);
  }

  async deleteReminder(reminderId: string): Promise<ApiResponse<void>> {
    return this.request<void>('delete', `/api/v1/reminders/${reminderId}`);
  }

  // Progress
  async getProgress(params?: { goal_id?: string; date_from?: string; date_to?: string }): Promise<ApiResponse<any[]>> {
    return this.request<any[]>('get', '/api/v1/progress', undefined, params);
  }

  async createProgress(progressData: any): Promise<ApiResponse<any>> {
    return this.request<any>('post', '/api/v1/progress', progressData);
  }

  // Chat
  async sendChatMessage(messageData: { message: string; context?: any }): Promise<ApiResponse<any>> {
    return this.request<any>('post', '/api/v1/chat', messageData);
  }

  async getChatHistory(params?: { limit?: number; offset?: number }): Promise<ApiResponse<any[]>> {
    return this.request<any[]>('get', '/api/v1/chat/history', undefined, params);
  }

  async getConversations(): Promise<ApiResponse<any[]>> {
    return this.request<any[]>('get', '/api/v1/chat/conversations');
  }
}

// Export singleton instance
export const apiService = new ApiService();
export default apiService;