/**
 * Role-Based Route Mapping
 */

export type UserRole = 'student' | 'coach' | 'admin';

export const ROLE_DASHBOARDS: Record<UserRole, string> = {
  student: '/dashboard',
  coach: '/coach/dashboard',
  admin: '/admin/dashboard',
};

export function getDashboardRoute(role: UserRole): string {
  return ROLE_DASHBOARDS[role] || '/dashboard';
}

export function canAccessRoute(userRole: UserRole, route: string): boolean {
  if (userRole === 'admin') return true;
  if (userRole === 'coach') return route.startsWith('/coach') || route.startsWith('/dashboard');
  if (userRole === 'student') return !route.startsWith('/coach') && !route.startsWith('/admin');
  return false;
}
