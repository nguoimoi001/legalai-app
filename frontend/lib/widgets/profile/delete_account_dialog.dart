import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../core/theme/app_theme.dart';
import '../../services/api_service.dart';
import '../../providers/auth_provider.dart';

class DeleteAccountDialog extends ConsumerStatefulWidget {
  const DeleteAccountDialog({super.key});

  @override
  ConsumerState<DeleteAccountDialog> createState() => _DeleteAccountDialogState();
}

class _DeleteAccountDialogState extends ConsumerState<DeleteAccountDialog> {
  final _passwordController = TextEditingController();
  final _confirmController = TextEditingController();
  bool _deleteContracts = false;
  bool _isDeleting = false;
  bool _obscurePassword = true;

  @override
  void dispose() {
    _passwordController.dispose();
    _confirmController.dispose();
    super.dispose();
  }

  Future<void> _deleteAccount() async {
    // Validate password
    if (_passwordController.text.isEmpty) {
      _showError('Vui lòng nhập mật khẩu');
      return;
    }

    // Validate confirmation text
    if (_confirmController.text != 'XÓA TÀI KHOẢN') {
      _showError('Vui lòng nhập chính xác "XÓA TÀI KHOẢN" để xác nhận');
      return;
    }

    setState(() => _isDeleting = true);

    try {
      final apiService = ref.read(apiServiceProvider);
      final result = await apiService.deleteOwnAccount(
        password: _passwordController.text,
        deleteContracts: _deleteContracts,
      );

      if (mounted) {
        Navigator.of(context).pop(true);
        
        // Show success message
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(result['message'] ?? 'Đã xóa tài khoản thành công'),
            backgroundColor: Colors.green,
          ),
        );

        // Logout
        ref.read(authProvider.notifier).logout();
      }
    } catch (e) {
      setState(() => _isDeleting = false);
      _showError('Lỗi: $e');
    }
  }

  void _showError(String msg) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text(msg), backgroundColor: Colors.red),
    );
  }

  @override
  Widget build(BuildContext context) {
    return AlertDialog(
      title: const Row(
        children: [
          Icon(Icons.warning, color: Colors.red, size: 28),
          SizedBox(width: 12),
          Text('⚠️ Xóa tài khoản vĩnh viễn'),
        ],
      ),
      content: SizedBox(
        width: 500,
        child: SingleChildScrollView(
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              // Warning message
              Container(
                padding: const EdgeInsets.all(16),
                decoration: BoxDecoration(
                  color: Colors.red.shade50,
                  borderRadius: BorderRadius.circular(8),
                  border: Border.all(color: Colors.red.shade200),
                ),
                child: const Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      '🚨 CẢNH BÁO QUAN TRỌNG',
                      style: TextStyle(
                        color: Colors.red,
                        fontWeight: FontWeight.bold,
                        fontSize: 16,
                      ),
                    ),
                    SizedBox(height: 8),
                    Text(
                      'Hành động này KHÔNG THỂ HOÀN TÁC!\n\n'
                      '• Tài khoản của bạn sẽ bị xóa vĩnh viễn\n'
                      '• Bạn sẽ không thể đăng nhập lại\n'
                      '• Dữ liệu cá nhân sẽ bị xóa theo PDPD 91/2025',
                      style: TextStyle(color: Colors.red, height: 1.5),
                    ),
                  ],
                ),
              ),
              
              const SizedBox(height: 24),
              
              // Delete contracts option
              CheckboxListTile(
                value: _deleteContracts,
                onChanged: (value) => setState(() => _deleteContracts = value ?? false),
                title: const Text('Xóa cả hợp đồng của tôi'),
                subtitle: Text(
                  _deleteContracts
                      ? 'Tất cả hợp đồng sẽ bị xóa vĩnh viễn'
                      : 'Hợp đồng sẽ được giữ lại (ẩn danh)',
                  style: TextStyle(
                    color: _deleteContracts ? Colors.red : Colors.grey,
                    fontSize: 12,
                  ),
                ),
                controlAffinity: ListTileControlAffinity.leading,
                contentPadding: EdgeInsets.zero,
              ),
              
              const SizedBox(height: 16),
              
              // Password field
              TextField(
                controller: _passwordController,
                obscureText: _obscurePassword,
                decoration: InputDecoration(
                  labelText: 'Nhập mật khẩu để xác nhận',
                  hintText: 'Mật khẩu hiện tại',
                  prefixIcon: const Icon(Icons.lock),
                  suffixIcon: IconButton(
                    icon: Icon(_obscurePassword ? Icons.visibility : Icons.visibility_off),
                    onPressed: () => setState(() => _obscurePassword = !_obscurePassword),
                  ),
                  border: const OutlineInputBorder(),
                ),
              ),
              
              const SizedBox(height: 16),
              
              // Confirmation text field
              TextField(
                controller: _confirmController,
                decoration: const InputDecoration(
                  labelText: 'Nhập "XÓA TÀI KHOẢN" để xác nhận',
                  hintText: 'XÓA TÀI KHOẢN',
                  prefixIcon: Icon(Icons.warning),
                  border: OutlineInputBorder(),
                ),
              ),
              
              const SizedBox(height: 16),
              
              // PDPD compliance notice
              Container(
                padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(
                  color: Colors.blue.shade50,
                  borderRadius: BorderRadius.circular(8),
                  border: Border.all(color: Colors.blue.shade200),
                ),
                child: const Row(
                  children: [
                    Icon(Icons.info, color: Colors.blue, size: 20),
                    SizedBox(width: 8),
                    Expanded(
                      child: Text(
                        'Tuân thủ PDPD 91/2025 - Quyền xóa dữ liệu cá nhân',
                        style: TextStyle(color: Colors.blue, fontSize: 12),
                      ),
                    ),
                  ],
                ),
              ),
            ],
          ),
        ),
      ),
      actions: [
        TextButton(
          onPressed: _isDeleting ? null : () => Navigator.of(context).pop(false),
          child: const Text('Hủy'),
        ),
        ElevatedButton(
          onPressed: _isDeleting ? null : _deleteAccount,
          style: ElevatedButton.styleFrom(
            backgroundColor: Colors.red,
            foregroundColor: Colors.white,
          ),
          child: _isDeleting
              ? const SizedBox(
                  width: 20,
                  height: 20,
                  child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white),
                )
              : const Text('XÓA TÀI KHOẢN'),
        ),
      ],
    );
  }
}
