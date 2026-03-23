import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../core/theme/app_theme.dart';
import '../../services/api_service.dart';

class DeleteUserDialog extends ConsumerStatefulWidget {
  final String userId;
  final String username;
  final int contractCount;

  const DeleteUserDialog({
    super.key,
    required this.userId,
    required this.username,
    required this.contractCount,
  });

  @override
  ConsumerState<DeleteUserDialog> createState() => _DeleteUserDialogState();
}

class _DeleteUserDialogState extends ConsumerState<DeleteUserDialog> {
  final _reasonController = TextEditingController();
  bool _deleteContracts = false;
  bool _isDeleting = false;

  @override
  void dispose() {
    _reasonController.dispose();
    super.dispose();
  }

  Future<void> _deleteUser() async {
    // Validate reason
    if (_reasonController.text.trim().isEmpty) {
      _showError('Vui lòng nhập lý do xóa tài khoản');
      return;
    }

    setState(() => _isDeleting = true);

    try {
      final apiService = ref.read(apiServiceProvider);
      final result = await apiService.deleteUserByAdmin(
        userId: widget.userId,
        deleteContracts: _deleteContracts,
        reason: _reasonController.text.trim(),
      );

      if (mounted) {
        Navigator.of(context).pop(true);
        
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(result['message'] ?? 'Đã xóa người dùng thành công'),
            backgroundColor: Colors.green,
          ),
        );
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
          Text('⚠️ Xóa người dùng'),
        ],
      ),
      content: SizedBox(
        width: 500,
        child: SingleChildScrollView(
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              // User info
              Container(
                padding: const EdgeInsets.all(16),
                decoration: BoxDecoration(
                  color: Colors.grey.shade100,
                  borderRadius: BorderRadius.circular(8),
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      'Người dùng: ${widget.username}',
                      style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 16),
                    ),
                    const SizedBox(height: 4),
                    Text(
                      'Số hợp đồng: ${widget.contractCount}',
                      style: const TextStyle(color: Colors.grey),
                    ),
                  ],
                ),
              ),
              
              const SizedBox(height: 16),
              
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
                      '🚨 CẢNH BÁO',
                      style: TextStyle(
                        color: Colors.red,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                    SizedBox(height: 8),
                    Text(
                      'Hành động này KHÔNG THỂ HOÀN TÁC!\n'
                      '• Tài khoản sẽ bị xóa vĩnh viễn\n'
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
                title: const Text('Xóa cả hợp đồng của người dùng'),
                subtitle: Text(
                  _deleteContracts
                      ? 'Tất cả ${widget.contractCount} hợp đồng sẽ bị xóa vĩnh viễn'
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
              
              // Reason field (required)
              TextField(
                controller: _reasonController,
                maxLines: 3,
                decoration: const InputDecoration(
                  labelText: 'Lý do xóa (bắt buộc)',
                  hintText: 'Nhập lý do xóa tài khoản này...',
                  prefixIcon: Icon(Icons.edit_note),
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
                        'Tuân thủ PDPD 91/2025 - Hành động sẽ được ghi log',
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
          onPressed: _isDeleting ? null : _deleteUser,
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
              : const Text('XÓA NGƯỜI DÙNG'),
        ),
      ],
    );
  }
}
