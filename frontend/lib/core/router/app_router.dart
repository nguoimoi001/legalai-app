import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import '../../screens/dashboard/dashboard_screen.dart';
import '../../screens/upload/upload_screen.dart';
import '../../screens/contract_detail/contract_detail_screen.dart';
import '../../screens/history/history_screen.dart';
import '../../screens/search_law/search_law_screen.dart';
import '../../screens/admin/rules_management_screen.dart';
import '../../screens/admin/user_management_screen.dart';
import '../../screens/admin/audit_logs_screen.dart';
import '../../screens/admin/legal_docs_screen.dart';
import '../../screens/admin/parallel_config_screen.dart';
import '../../screens/admin/admin_dashboard_screen.dart';
import '../../screens/admin/health_monitoring_screen.dart';
// import '../../screens/admin/system_config_page.dart';  // Temporarily disabled
// import '../../screens/admin/admin_dashboard_page.dart';  // Old version
import '../../screens/report/report_screen.dart';
import '../../screens/auth/login_screen.dart';
import '../../screens/auth/register_screen.dart';
import '../../screens/profile/profile_screen.dart';
import '../../widgets/layout/main_layout.dart';
import '../../providers/auth_provider.dart';

// Router notifier to listen to auth changes and trigger refresh
class RouterNotifier extends ChangeNotifier {
  final Ref _ref;
  bool _wasLoading = true;
  
  RouterNotifier(this._ref) {
    _ref.listen(authProvider, (previous, next) {
      // Chỉ notify khi auth state thực sự thay đổi
      final wasAuthenticated = previous?.isAuthenticated ?? false;
      final isAuthenticated = next.isAuthenticated;
      final wasLoading = previous?.isLoading ?? true;
      final isLoading = next.isLoading;
      
      // Notify khi:
      // 1. Loading state thay đổi (từ loading -> loaded)
      // 2. Auth state thay đổi (login/logout)
      if (wasLoading != isLoading || wasAuthenticated != isAuthenticated) {
        debugPrint('🔄 RouterNotifier: Auth changed - wasLoading: $wasLoading -> isLoading: $isLoading, wasAuth: $wasAuthenticated -> isAuth: $isAuthenticated');
        notifyListeners();
      }
    });
  }
}

final routerNotifierProvider = Provider<RouterNotifier>((ref) {
  return RouterNotifier(ref);
});

// Global router provider - creates router once and caches it
final routerProvider = Provider<GoRouter>((ref) {
  final notifier = ref.read(routerNotifierProvider);
  
  return GoRouter(
    // Don't set initialLocation - let GoRouter read from browser URL
    refreshListenable: notifier,
    debugLogDiagnostics: true, // Enable debug logging
    redirect: (context, state) {
      final authState = ref.watch(authProvider);
      final isAuthenticated = authState.isAuthenticated;
      final isLoading = authState.isLoading;
      final currentPath = state.uri.path;
      final isLoginRoute = currentPath == '/login' || currentPath == '/register';

      // Debug logging
      debugPrint('🔀 Router redirect - Path: $currentPath, Auth: $isAuthenticated, Loading: $isLoading');

      // Nếu đang loading auth, CHẶN navigation bằng cách redirect về "/" tạm thời
      // Sau khi auth load xong, RouterNotifier sẽ trigger refresh
      if (isLoading) {
        debugPrint('⏳ Auth loading, staying on current path');
        // Không redirect - giữ nguyên URL hiện tại
        return null;
      }

      // If not authenticated and not on login/register, redirect to login
      if (!isAuthenticated && !isLoginRoute) {
        debugPrint('🔒 Redirecting to login');
        return '/login';
      }

      // If authenticated and on login/register, redirect to dashboard
      if (isAuthenticated && isLoginRoute) {
        debugPrint('✅ Authenticated, redirecting to dashboard');
        return '/';
      }

      // Stay on current page
      debugPrint('✨ Staying on: $currentPath');
      return null;
    },
      routes: [
        // Login Route (no layout)
        GoRoute(
          path: '/login',
          name: 'login',
          builder: (context, state) => const LoginScreen(),
        ),
        
        // Register Route (no layout)
        GoRoute(
          path: '/register',
          name: 'register',
          builder: (context, state) => const RegisterScreen(),
        ),
        
        // Main Routes (with layout)
        ShellRoute(
          builder: (context, state, child) {
            return MainLayout(child: child);
          },
          routes: [
            // Dashboard
            GoRoute(
              path: '/',
              name: 'dashboard',
              builder: (context, state) => const DashboardScreen(),
            ),
            
            // Upload Contract (UC01) - User & Admin
            GoRoute(
              path: '/upload',
              name: 'upload',
              builder: (context, state) => const UploadScreen(),
            ),
            
            // Contract Detail (UC07 + UC06) - User & Admin
            GoRoute(
              path: '/contracts/:id',
              name: 'contract-detail',
              builder: (context, state) {
                final contractId = state.pathParameters['id']!;
                return ContractDetailScreen(contractId: contractId);
              },
            ),
            
            // History (UC09) - User & Admin
            GoRoute(
              path: '/history',
              name: 'history',
              builder: (context, state) => const HistoryScreen(),
            ),
            
            // Search Law (UC08) - User & Admin
            GoRoute(
              path: '/search-law',
              name: 'search-law',
              builder: (context, state) => const SearchLawScreen(),
            ),
            
            // Report (UC11) - User & Admin
            GoRoute(
              path: '/report/:contractId',
              name: 'report',
              builder: (context, state) {
                final contractId = state.pathParameters['contractId']!;
                return ReportScreen(contractId: contractId);
              },
            ),
            
            // Profile - User & Admin
            GoRoute(
              path: '/profile',
              name: 'profile',
              builder: (context, state) => const ProfileScreen(),
            ),
            
            // ========================================
            // ADMIN ONLY ROUTES
            // ========================================
            
            // Admin - Rules Management (UC10)
            GoRoute(
              path: '/admin/rules',
              name: 'admin-rules',
              builder: (context, state) => const RulesManagementScreen(),
            ),
            
            // Admin - User Management
            GoRoute(
              path: '/admin/users',
              name: 'admin-users',
              builder: (context, state) => const UserManagementScreen(),
            ),
            
            // Admin - Audit Logs
            GoRoute(
              path: '/admin/audit-logs',
              name: 'admin-audit-logs',
              builder: (context, state) => const AuditLogsScreen(),
            ),
            
            // Admin - Legal Docs / Knowledge Base
            GoRoute(
              path: '/admin/legal-docs',
              name: 'admin-legal-docs',
              builder: (context, state) => const LegalDocsScreen(),
            ),
            
            // Admin - Parallel Processing Config
            GoRoute(
              path: '/admin/parallel-config',
              name: 'admin-parallel-config',
              builder: (context, state) => const ParallelConfigScreen(),
            ),
            
            // Admin - System Config (LLM Mode, Health)
            // GoRoute(
            //   path: '/admin/system',
            //   name: 'admin-system',
            //   builder: (context, state) => const SystemConfigPage(),
            // ),
            
            // Admin - Dashboard Stats
            GoRoute(
              path: '/admin/dashboard',
              name: 'admin-dashboard',
              builder: (context, state) => const AdminDashboardScreen(),
            ),
            
            // Admin - Health Monitoring
            GoRoute(
              path: '/admin/health',
              name: 'admin-health',
              builder: (context, state) => const HealthMonitoringScreen(),
            ),
          ],
        ),
      ],
      
      // Error handling
      errorBuilder: (context, state) => Scaffold(
        body: Center(
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              const Icon(Icons.error_outline, size: 64, color: Colors.red),
              const SizedBox(height: 16),
              Text(
                'Trang không tồn tại',
                style: Theme.of(context).textTheme.headlineMedium,
              ),
              const SizedBox(height: 8),
              Text(
                state.error.toString(),
                style: Theme.of(context).textTheme.bodyMedium,
              ),
              const SizedBox(height: 24),
              ElevatedButton(
                onPressed: () => context.go('/'),
                child: const Text('Về trang chủ'),
              ),
            ],
          ),
        ),
      ),
    );
  },
);

// Keep class for backward compatibility if needed
class AppRouter {
  static GoRouter getRouter(WidgetRef ref) {
    return ref.read(routerProvider);
  }
}
