import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import '../../core/theme/app_theme.dart';
import '../../providers/auth_provider.dart';
import '../../models/user_model.dart';
import '../common/theme_toggle_button.dart';

class Sidebar extends ConsumerWidget {
  const Sidebar({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final currentRoute = GoRouterState.of(context).uri.path;
    final isDesktop = MediaQuery.of(context).size.width >= 1024;
    final authState = ref.watch(authProvider);
    final userRole = authState.user?.role ?? UserRole.viewer;
    final isAdmin = userRole == UserRole.admin;

    return Container(
      width: isDesktop ? 280 : null,
      decoration: BoxDecoration(
        color: Theme.of(context).colorScheme.surface,
        border: Border(
          right: BorderSide(
            color: Theme.of(context).dividerColor,
            width: 1,
          ),
        ),
      ),
      child: ListView(
        padding: const EdgeInsets.symmetric(vertical: 16),
        children: [
          // User Info
          if (authState.user != null) ...[
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
              child: Container(
                padding: const EdgeInsets.all(16),
                decoration: BoxDecoration(
                  color: Theme.of(context).colorScheme.primary.withOpacity(0.1),
                  borderRadius: BorderRadius.circular(12),
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      children: [
                        CircleAvatar(
                          backgroundColor: Theme.of(context).colorScheme.primary,
                          radius: 24,
                          child: Text(
                            authState.user!.fullName[0].toUpperCase(),
                            style: const TextStyle(
                              color: Colors.white,
                              fontSize: 20,
                              fontWeight: FontWeight.bold,
                            ),
                          ),
                        ),
                        const SizedBox(width: 12),
                        Expanded(
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Text(
                                authState.user!.fullName,
                                style: Theme.of(context).textTheme.bodyLarge?.copyWith(
                                      fontWeight: FontWeight.w600,
                                    ),
                                maxLines: 1,
                                overflow: TextOverflow.ellipsis,
                              ),
                              const SizedBox(height: 2),
                              Container(
                                padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2),
                                decoration: BoxDecoration(
                                  color: isAdmin ? AppTheme.riskHigh : AppTheme.primaryColor,
                                  borderRadius: BorderRadius.circular(4),
                                ),
                                child: Text(
                                  authState.user!.roleDisplayName,
                                  style: Theme.of(context).textTheme.bodySmall?.copyWith(
                                        color: Colors.white,
                                        fontSize: 10,
                                        fontWeight: FontWeight.w600,
                                      ),
                                ),
                              ),
                            ],
                          ),
                        ),
                      ],
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 8),
            const Divider(height: 1),
            const SizedBox(height: 8),
          ],
          
          // Main Navigation (User & Admin)
          _buildSectionHeader(context, 'CHÍNH'),
          _buildMenuItem(
            context,
            icon: Icons.dashboard_outlined,
            activeIcon: Icons.dashboard,
            label: 'Tổng quan',
            route: '/',
            isActive: currentRoute == '/',
          ),
          _buildMenuItem(
            context,
            icon: Icons.upload_file_outlined,
            activeIcon: Icons.upload_file,
            label: 'Tải lên hợp đồng',
            route: '/upload',
            isActive: currentRoute == '/upload',
          ),
          _buildMenuItem(
            context,
            icon: Icons.history_outlined,
            activeIcon: Icons.history,
            label: 'Lịch sử phân tích',
            route: '/history',
            isActive: currentRoute == '/history',
          ),
          
          const SizedBox(height: 16),
          const Divider(height: 1),
          const SizedBox(height: 16),
          
          // Tools (User & Admin)
          _buildSectionHeader(context, 'CÔNG CỤ'),
          _buildMenuItem(
            context,
            icon: Icons.search_outlined,
            activeIcon: Icons.search,
            label: 'Tra cứu pháp luật',
            route: '/search-law',
            isActive: currentRoute == '/search-law',
          ),
          
          // Admin Section
          if (isAdmin) ...[
            const SizedBox(height: 16),
            const Divider(height: 1),
            const SizedBox(height: 16),
            
            _buildSectionHeader(context, 'QUẢN TRỊ'),
            _buildMenuItem(
              context,
              icon: Icons.rule_outlined,
              activeIcon: Icons.rule,
              label: 'Quản lý quy tắc',
              route: '/admin/rules',
              isActive: currentRoute == '/admin/rules',
              badge: 'Admin',
            ),
            _buildMenuItem(
              context,
              icon: Icons.people_outline,
              activeIcon: Icons.people,
              label: 'Quản lý người dùng',
              route: '/admin/users',
              isActive: currentRoute == '/admin/users',
              badge: 'Admin',
            ),
            _buildMenuItem(
              context,
              icon: Icons.history_outlined,
              activeIcon: Icons.history,
              label: 'Nhật ký hệ thống',
              route: '/admin/audit-logs',
              isActive: currentRoute == '/admin/audit-logs',
              badge: 'Admin',
            ),
            _buildMenuItem(
              context,
              icon: Icons.library_books_outlined,
              activeIcon: Icons.library_books,
              label: 'Văn bản pháp luật',
              route: '/admin/legal-docs',
              isActive: currentRoute == '/admin/legal-docs',
              badge: 'RAG',
            ),
            _buildMenuItem(
              context,
              icon: Icons.speed_outlined,
              activeIcon: Icons.speed,
              label: 'Parallel Processing',
              route: '/admin/parallel-config',
              isActive: currentRoute == '/admin/parallel-config',
              badge: 'NEW',
            ),
            // Temporarily disabled - SystemConfigPage has compilation issues
            // _buildMenuItem(
            //   context,
            //   icon: Icons.cloud_outlined,
            //   activeIcon: Icons.cloud,
            //   label: 'Cấu hình hệ thống',
            //   route: '/admin/system',
            //   isActive: currentRoute == '/admin/system',
            //   badge: 'AI',
            // ),
            _buildMenuItem(
              context,
              icon: Icons.bar_chart_outlined,
              activeIcon: Icons.bar_chart,
              label: 'Thống kê chi tiết',
              route: '/admin/dashboard',
              isActive: currentRoute == '/admin/dashboard',
              badge: 'Stats',
            ),
            _buildMenuItem(
              context,
              icon: Icons.monitor_heart_outlined,
              activeIcon: Icons.monitor_heart,
              label: 'Health Monitor',
              route: '/admin/health',
              isActive: currentRoute == '/admin/health',
              badge: 'Live',
            ),
          ],
          
          const SizedBox(height: 24),
          
          // Theme Toggle
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: 16),
            child: Row(
              children: [
                Icon(
                  Icons.brightness_6_outlined,
                  color: Theme.of(context).colorScheme.onSurface.withOpacity(0.6),
                  size: 20,
                ),
                const SizedBox(width: 12),
                Text(
                  'Giao diện',
                  style: Theme.of(context).textTheme.bodyMedium,
                ),
                const Spacer(),
                const ThemeToggleButton(),
              ],
            ),
          ),
          
          const SizedBox(height: 16),
          
          // Help Section
          if (isDesktop) ...[
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 16),
              child: Container(
                padding: const EdgeInsets.all(16),
                decoration: BoxDecoration(
                  color: Theme.of(context).colorScheme.primary.withOpacity(0.1),
                  borderRadius: BorderRadius.circular(12),
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Icon(
                      Icons.help_outline,
                      color: Theme.of(context).colorScheme.primary,
                      size: 32,
                    ),
                    const SizedBox(height: 12),
                    Text(
                      'Cần trợ giúp?',
                      style: Theme.of(context).textTheme.titleMedium?.copyWith(
                            color: Theme.of(context).colorScheme.primary,
                          ),
                    ),
                    const SizedBox(height: 4),
                    Text(
                      'Xem hướng dẫn sử dụng hoặc liên hệ hỗ trợ',
                      style: Theme.of(context).textTheme.bodySmall,
                    ),
                    const SizedBox(height: 12),
                    SizedBox(
                      width: double.infinity,
                      child: OutlinedButton(
                        onPressed: () {
                          // TODO: Show help
                        },
                        style: OutlinedButton.styleFrom(
                          side: BorderSide(color: Theme.of(context).colorScheme.primary),
                          padding: const EdgeInsets.symmetric(vertical: 12),
                        ),
                        child: const Text('Xem hướng dẫn'),
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ],
        ],
      ),
    );
  }

  Widget _buildSectionHeader(BuildContext context, String title) {
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 8),
      child: Text(
        title,
        style: Theme.of(context).textTheme.bodySmall?.copyWith(
              fontWeight: FontWeight.w600,
              letterSpacing: 0.5,
            ),
      ),
    );
  }

  Widget _buildMenuItem(
    BuildContext context, {
    required IconData icon,
    required IconData activeIcon,
    required String label,
    required String route,
    required bool isActive,
    String? badge,
  }) {
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 2),
      child: Material(
        color: Colors.transparent,
        child: InkWell(
          onTap: () {
            context.go(route);
            // Close drawer on mobile
            if (MediaQuery.of(context).size.width < 1024) {
              Navigator.of(context).pop();
            }
          },
          borderRadius: BorderRadius.circular(8),
          child: Container(
            padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 12),
            decoration: BoxDecoration(
              color: isActive
                  ? Theme.of(context).colorScheme.primary.withOpacity(0.1)
                  : Colors.transparent,
              borderRadius: BorderRadius.circular(8),
            ),
            child: Row(
              children: [
                Icon(
                  isActive ? activeIcon : icon,
                  color: isActive 
                      ? Theme.of(context).colorScheme.primary 
                      : Theme.of(context).colorScheme.onSurface.withOpacity(0.6),
                  size: 22,
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: Text(
                    label,
                    style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                          color: isActive
                              ? Theme.of(context).colorScheme.primary
                              : Theme.of(context).colorScheme.onSurface,
                          fontWeight: isActive ? FontWeight.w600 : FontWeight.normal,
                        ),
                  ),
                ),
                if (badge != null)
                  Container(
                    padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2),
                    decoration: BoxDecoration(
                      color: AppTheme.riskHigh.withOpacity(0.2),
                      borderRadius: BorderRadius.circular(4),
                    ),
                    child: Text(
                      badge,
                      style: Theme.of(context).textTheme.bodySmall?.copyWith(
                            color: AppTheme.riskHigh,
                            fontWeight: FontWeight.w600,
                            fontSize: 10,
                          ),
                    ),
                  ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
