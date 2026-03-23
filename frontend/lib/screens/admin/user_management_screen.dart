import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../core/theme/app_theme.dart';
import '../../services/api_service.dart';
import '../../widgets/admin/delete_user_dialog.dart';

class UserManagementScreen extends ConsumerStatefulWidget {
  const UserManagementScreen({super.key});

  @override
  ConsumerState<UserManagementScreen> createState() => _UserManagementScreenState();
}

class _UserManagementScreenState extends ConsumerState<UserManagementScreen> {
  List<dynamic> _users = [];
  bool _isLoading = true;

  @override
  void initState() {
    super.initState();
    _loadUsers();
  }

  Future<void> _loadUsers() async {
    setState(() => _isLoading = true);
    try {
      final apiService = ref.read(apiServiceProvider);
      final users = await apiService.get('/api/admin/users');
      setState(() {
        _users = users;
        _isLoading = false;
      });
    } catch (e) {
      setState(() => _isLoading = false);
      _showError('Lỗi: $e');
    }
  }

  void _showError(String msg) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text(msg), backgroundColor: Colors.red),
    );
  }

  void _showSuccess(String msg) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text(msg), backgroundColor: Colors.green),
    );
  }

  Future<void> _resetPassword(String userId, String username) async {
    final confirm = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('🔑 Reset mật khẩu'),
        content: Text('Reset mật khẩu cho "$username"?'),
        actions: [
          TextButton(onPressed: () => Navigator.pop(ctx, false), child: const Text('Hủy')),
          ElevatedButton(onPressed: () => Navigator.pop(ctx, true), child: const Text('Reset')),
        ],
      ),
    );

    if (confirm == true) {
      try {
        final apiService = ref.read(apiServiceProvider);
        final result = await apiService.post('/api/admin/users/$userId/reset-password', body: {});
        
        showDialog(
          context: context,
          builder: (ctx) => AlertDialog(
            title: const Text('✅ Reset thành công'),
            content: Column(
              mainAxisSize: MainAxisSize.min,
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text('Mật khẩu tạm thời:'),
                const SizedBox(height: 8),
                SelectableText(
                  result['temp_password'] ?? '',
                  style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 18, fontFamily: 'monospace'),
                ),
                const SizedBox(height: 8),
                const Text('Gửi mật khẩu này cho user và yêu cầu đổi ngay.',
                    style: TextStyle(color: Colors.orange)),
              ],
            ),
            actions: [
              ElevatedButton(onPressed: () => Navigator.pop(ctx), child: const Text('OK')),
            ],
          ),
        );
      } catch (e) {
        _showError('Lỗi reset: $e');
      }
    }
  }

  Future<void> _toggleActive(String userId, String username, bool currentActive) async {
    final action = currentActive ? 'khóa' : 'mở khóa';
    final confirm = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: Text('${currentActive ? '🔒' : '🔓'} ${action.toUpperCase()} tài khoản'),
        content: Text('Bạn có chắc muốn $action "$username"?'),
        actions: [
          TextButton(onPressed: () => Navigator.pop(ctx, false), child: const Text('Hủy')),
          ElevatedButton(
            onPressed: () => Navigator.pop(ctx, true),
            style: ElevatedButton.styleFrom(
              backgroundColor: currentActive ? Colors.red : Colors.green,
            ),
            child: Text(action.toUpperCase()),
          ),
        ],
      ),
    );

    if (confirm == true) {
      try {
        final apiService = ref.read(apiServiceProvider);
        await apiService.post('/api/admin/users/$userId/toggle-active', body: {});
        _showSuccess('Đã $action tài khoản $username');
        _loadUsers();
      } catch (e) {
        _showError('Lỗi: $e');
      }
    }
  }

  Future<void> _deleteUser(String userId, String username) async {
    // Get user details for contract count
    final user = _users.firstWhere((u) => u['id'] == userId);
    final contractCount = user['contract_count'] ?? 0;
    
    final result = await showDialog<bool>(
      context: context,
      builder: (ctx) => DeleteUserDialog(
        userId: userId,
        username: username,
        contractCount: contractCount,
      ),
    );

    if (result == true) {
      _loadUsers();
    }
  }

  @override
  Widget build(BuildContext context) {
    final totalUsers = _users.length;
    final adminCount = _users.where((u) => u['role'] == 'admin').length;
    final activeCount = _users.where((u) => u['is_active'] == true).length;
    final totalContracts = _users.fold<int>(0, (sum, u) => sum + (u['contract_count'] as int? ?? 0));

    if (_isLoading) {
      return const Center(child: CircularProgressIndicator());
    }

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        // Header
        Row(
          mainAxisAlignment: MainAxisAlignment.spaceBetween,
          children: [
            Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text('Quản lý người dùng', style: Theme.of(context).textTheme.displaySmall),
                const SizedBox(height: 4),
                Text('Quản lý tài khoản và phân quyền người dùng', style: Theme.of(context).textTheme.bodyMedium),
              ],
            ),
            Row(
              children: [
                IconButton(icon: const Icon(Icons.refresh), onPressed: _loadUsers, tooltip: 'Làm mới'),
                const SizedBox(width: 8),
                ElevatedButton.icon(
                  onPressed: () {}, // TODO: Add user dialog
                  icon: const Icon(Icons.person_add),
                  label: const Text('Thêm người dùng'),
                ),
              ],
            ),
          ],
        ),
        
        const SizedBox(height: 24),
        
        // Stats Cards
        Row(
          children: [
            Expanded(child: _buildStatCard(context, 'Tổng người dùng', '$totalUsers', Icons.people, AppTheme.primaryColor)),
            const SizedBox(width: 16),
            Expanded(child: _buildStatCard(context, 'Admin', '$adminCount', Icons.admin_panel_settings, AppTheme.riskHigh)),
            const SizedBox(width: 16),
            Expanded(child: _buildStatCard(context, 'Đang hoạt động', '$activeCount', Icons.person, AppTheme.riskLow)),
            const SizedBox(width: 16),
            Expanded(child: _buildStatCard(context, 'Tổng hợp đồng', '$totalContracts', Icons.description, AppTheme.riskMedium)),
          ],
        ),
        
        const SizedBox(height: 24),
        
        // Users Table
        Expanded(
          child: Card(
            child: Padding(
              padding: const EdgeInsets.all(24),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      Text('Danh sách người dùng', style: Theme.of(context).textTheme.titleLarge),
                      OutlinedButton.icon(
                        onPressed: () {},
                        icon: const Icon(Icons.download, size: 18),
                        label: const Text('Xuất Excel'),
                      ),
                    ],
                  ),
                  const SizedBox(height: 16),
                  Expanded(
                    child: SingleChildScrollView(
                      scrollDirection: Axis.horizontal,
                      child: SingleChildScrollView(
                        child: DataTable(
                          columnSpacing: 24,
                          columns: const [
                            DataColumn(label: Text('Họ tên')),
                            DataColumn(label: Text('Email')),
                            DataColumn(label: Text('Vai trò')),
                            DataColumn(label: Text('Trạng thái')),
                            DataColumn(label: Text('Hợp đồng')),
                            DataColumn(label: Text('Đăng nhập cuối')),
                            DataColumn(label: Text('Thao tác')),
                          ],
                          rows: _users.map((user) => _buildUserRow(user)).toList(),
                        ),
                      ),
                    ),
                  ),
                ],
              ),
            ),
          ),
        ),
      ],
    );
  }

  Widget _buildStatCard(BuildContext context, String title, String value, IconData icon, Color color) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(20),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Container(
                  padding: const EdgeInsets.all(12),
                  decoration: BoxDecoration(color: color.withOpacity(0.1), borderRadius: BorderRadius.circular(8)),
                  child: Icon(icon, color: color, size: 24),
                ),
              ],
            ),
            const SizedBox(height: 16),
            Text(value, style: Theme.of(context).textTheme.displayMedium?.copyWith(fontWeight: FontWeight.bold)),
            const SizedBox(height: 4),
            Text(title, style: Theme.of(context).textTheme.bodyMedium),
          ],
        ),
      ),
    );
  }

  DataRow _buildUserRow(Map<String, dynamic> user) {
    final userId = user['id'] as String;
    final name = user['full_name'] ?? user['username'] ?? 'Unknown';
    final email = user['email'] ?? '';
    final role = user['role'] ?? 'user';
    final isActive = user['is_active'] ?? true;
    final contractCount = user['contract_count'] ?? 0;
    final lastLogin = user['last_login'];
    
    String formatLastLogin(String? iso) {
      if (iso == null) return 'Chưa đăng nhập';
      try {
        final dt = DateTime.parse(iso);
        return '${dt.day}/${dt.month}/${dt.year}';
      } catch (_) {
        return iso;
      }
    }

    return DataRow(
      cells: [
        DataCell(Text(name)),
        DataCell(Text(email)),
        DataCell(
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
            decoration: BoxDecoration(
              color: role == 'admin' ? AppTheme.riskHigh.withOpacity(0.1) : AppTheme.primaryColor.withOpacity(0.1),
              borderRadius: BorderRadius.circular(4),
            ),
            child: Text(
              role == 'admin' ? 'Admin' : role == 'legal' ? 'Legal' : 'User',
              style: TextStyle(
                color: role == 'admin' ? AppTheme.riskHigh : AppTheme.primaryColor,
                fontWeight: FontWeight.w600,
                fontSize: 12,
              ),
            ),
          ),
        ),
        DataCell(
          Row(
            children: [
              Container(
                width: 8,
                height: 8,
                decoration: BoxDecoration(
                  color: isActive ? AppTheme.riskLow : AppTheme.textTertiary,
                  shape: BoxShape.circle,
                ),
              ),
              const SizedBox(width: 8),
              Text(isActive ? 'Hoạt động' : 'Đã khóa'),
            ],
          ),
        ),
        DataCell(Text('$contractCount')),
        DataCell(Text(formatLastLogin(lastLogin))),
        DataCell(
          Row(
            mainAxisSize: MainAxisSize.min,
            children: [
              // Reset Password
              IconButton(
                icon: const Icon(Icons.key, size: 18),
                onPressed: () => _resetPassword(userId, name),
                tooltip: 'Reset mật khẩu',
              ),
              // Toggle Active
              IconButton(
                icon: Icon(
                  isActive ? Icons.lock : Icons.lock_open,
                  size: 18,
                  color: isActive ? AppTheme.riskHigh : AppTheme.riskLow,
                ),
                onPressed: () => _toggleActive(userId, name, isActive),
                tooltip: isActive ? 'Khóa tài khoản' : 'Mở khóa',
              ),
              // Delete
              IconButton(
                icon: const Icon(Icons.delete, size: 18, color: Colors.red),
                onPressed: () => _deleteUser(userId, name),
                tooltip: 'Xóa người dùng',
              ),
            ],
          ),
        ),
      ],
    );
  }
}
