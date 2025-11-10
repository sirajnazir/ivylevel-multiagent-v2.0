/**
 * API Library Barrel Export
 *
 * Centralized exports for API client and endpoints.
 */

export { apiClient, ApiClient } from './client';
export type { ApiResponse, ApiError } from './client';
export { api } from './endpoints';
export * from './endpoints';
