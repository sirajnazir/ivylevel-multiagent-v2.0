/**
 * API Client with Trace Support
 *
 * Centralized API client for all backend communication.
 * Per CLAUDE.md: All API calls must be traced.
 *
 * Features:
 * - Automatic trace logging
 * - Error handling
 * - Request/response interceptors
 * - Type-safe endpoints
 */

import { trace } from '../trace';

export interface ApiResponse<T = any> {
  data: T;
  success: boolean;
  message?: string;
  error?: string;
}

export interface ApiError {
  message: string;
  status?: number;
  code?: string;
  details?: any;
}

class ApiClient {
  private baseUrl: string;
  private defaultHeaders: HeadersInit;

  constructor() {
    this.baseUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
    this.defaultHeaders = {
      'Content-Type': 'application/json',
    };
  }

  /**
   * Make a traced HTTP request
   */
  private async request<T>(
    method: string,
    endpoint: string,
    options?: {
      body?: any;
      headers?: HeadersInit;
      params?: Record<string, string>;
    }
  ): Promise<T> {
    const traceId = trace.start(`API:${method} ${endpoint}`, {
      endpoint,
      method,
      params: options?.params,
    });

    try {
      const url = new URL(endpoint, this.baseUrl);

      // Add query parameters
      if (options?.params) {
        Object.entries(options.params).forEach(([key, value]) => {
          url.searchParams.append(key, value);
        });
      }

      // Get auth token from localStorage
      const token = typeof window !== 'undefined' ? localStorage.getItem('ivylevel_access_token') : null;

      const response = await fetch(url.toString(), {
        method,
        headers: {
          ...this.defaultHeaders,
          ...(token ? { Authorization: `Bearer ${token}` } : {}),
          ...options?.headers,
        },
        body: options?.body ? JSON.stringify(options.body) : undefined,
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw {
          message: errorData.message || `HTTP ${response.status}: ${response.statusText}`,
          status: response.status,
          details: errorData,
        } as ApiError;
      }

      const data = await response.json();
      trace.success(traceId, { status: response.status });
      return data;
    } catch (error) {
      trace.error(traceId, error);
      throw error;
    }
  }

  /**
   * HTTP Methods
   */

  async get<T = any>(endpoint: string, params?: Record<string, string>): Promise<T> {
    return this.request<T>('GET', endpoint, { params });
  }

  async post<T = any>(endpoint: string, body: any): Promise<T> {
    return this.request<T>('POST', endpoint, { body });
  }

  async put<T = any>(endpoint: string, body: any): Promise<T> {
    return this.request<T>('PUT', endpoint, { body });
  }

  async patch<T = any>(endpoint: string, body: any): Promise<T> {
    return this.request<T>('PATCH', endpoint, { body });
  }

  async delete<T = any>(endpoint: string): Promise<T> {
    return this.request<T>('DELETE', endpoint);
  }
}

// Export singleton instance
export const apiClient = new ApiClient();

// Export class for testing
export { ApiClient };
