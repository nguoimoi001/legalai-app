import 'package:flutter/material.dart';
import '../../services/api_service.dart';
import '../../core/theme/app_theme.dart';

class ParallelConfigScreen extends StatefulWidget {
  const ParallelConfigScreen({super.key});

  @override
  State<ParallelConfigScreen> createState() => _ParallelConfigScreenState();
}

class _ParallelConfigScreenState extends State<ParallelConfigScreen> {
  bool _isLoading = true;
  String _currentMode = 'standard';
  List<Map<String, dynamic>> _modes = [];
  bool _isSaving = false;

  @override
  void initState() {
    super.initState();
    _loadParallelMode();
  }

  Future<void> _loadParallelMode() async {
    setState(() => _isLoading = true);
    
    try {
      final response = await apiService.getParallelMode();
      setState(() {
        _currentMode = response['mode'] ?? 'standard';
        _modes = List<Map<String, dynamic>>.from(response['modes'] ?? []);
        _isLoading = false;
      });
    } catch (e) {
      setState(() => _isLoading = false);
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text('Lỗi tải cấu hình: $e'),
            backgroundColor: AppTheme.riskHigh,
          ),
        );
      }
    }
  }

  Future<void> _updateMode(String mode) async {
    setState(() => _isSaving = true);

    
    try {
      final response = await apiService.updateParallelMode(mode);
      
      setState(() {
        _currentMode = mode;
        _isSaving = false;
      });
      
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(response['message'] ?? 'Đã cập nhật mode'),
            backgroundColor: Colors.green,
            duration: const Duration(seconds: 5),
          ),
        );
      }
    } catch (e) {
      setState(() => _isSaving = false);
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text('Lỗi cập nhật: $e'),
            backgroundColor: AppTheme.riskHigh,
          ),
        );
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Cấu hình Parallel Processing'),
      ),
      body: _isLoading
          ? const Center(child: CircularProgressIndicator())
          : SingleChildScrollView(
              padding: const EdgeInsets.all(24),
              child: Center(
                child: Container(
                  constraints: const BoxConstraints(maxWidth: 800),
                  child: Card(
                    child: Padding(
                      padding: const EdgeInsets.all(24),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            'Chế độ Parallel Processing',
                            style: Theme.of(context).textTheme.headlineSmall,
                          ),

                          const SizedBox(height: 8),
                          Text(
                            'Chọn số workers để xử lý song song các điều khoản',
                            style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                                  color: AppTheme.textSecondary,
                                ),
                          ),
                          const SizedBox(height: 24),
                          
                          // Mode options
                          ..._modes.map((mode) {
                            final value = mode['value'] as String;
                            final label = mode['label'] as String;
                            final workers = mode['workers'] as int;
                            final speed = mode['speed'] as String;
                            final ram = mode['ram'] as String;
                            final recommended = mode['recommended'] as bool;
                            
                            return RadioListTile<String>(
                              title: Row(
                                children: [
                                  Text(label),
                                  if (recommended) ...[
                                    const SizedBox(width: 8),
                                    Container(
                                      padding: const EdgeInsets.symmetric(
                                        horizontal: 8,
                                        vertical: 2,
                                      ),
                                      decoration: BoxDecoration(
                                        color: AppTheme.primaryColor.withOpacity(0.1),
                                        borderRadius: BorderRadius.circular(4),
                                      ),
                                      child: Text(
                                        'Khuyến nghị',
                                        style: Theme.of(context).textTheme.bodySmall?.copyWith(
                                              color: AppTheme.primaryColor,
                                              fontWeight: FontWeight.w600,
                                            ),
                                      ),
                                    ),
                                  ],
                                ],
                              ),
                              subtitle: Text(
                                '$workers worker${workers > 1 ? 's' : ''} • $speed • $ram RAM',
                                style: Theme.of(context).textTheme.bodySmall,
                              ),
                              value: value,
                              groupValue: _currentMode,
                              onChanged: _isSaving ? null : (newValue) {
                                if (newValue != null) {
                                  _updateMode(newValue);
                                }
                              },
                            );
                          }).toList(),

                          
                          const SizedBox(height: 24),
                          
                          // Warning
                          Container(
                            padding: const EdgeInsets.all(16),
                            decoration: BoxDecoration(
                              color: Colors.orange.withOpacity(0.1),
                              borderRadius: BorderRadius.circular(8),
                              border: Border.all(
                                color: Colors.orange.withOpacity(0.3),
                              ),
                            ),
                            child: Row(
                              children: [
                                const Icon(
                                  Icons.warning_amber,
                                  color: Colors.orange,
                                  size: 24,
                                ),
                                const SizedBox(width: 12),
                                Expanded(
                                  child: Text(
                                    'Thay đổi mode yêu cầu khởi động lại backend để áp dụng',
                                    style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                                          color: Colors.orange[900],
                                        ),
                                  ),
                                ),
                              ],
                            ),
                          ),
                          
                          const SizedBox(height: 24),
                          
                          // Info
                          Container(
                            padding: const EdgeInsets.all(16),
                            decoration: BoxDecoration(
                              color: AppTheme.primaryColor.withOpacity(0.05),
                              borderRadius: BorderRadius.circular(8),
                            ),
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                Row(
                                  children: [
                                    Icon(
                                      Icons.info_outline,
                                      color: AppTheme.primaryColor,
                                      size: 20,
                                    ),
                                    const SizedBox(width: 8),
                                    Text(
                                      'Thông tin',
                                      style: Theme.of(context).textTheme.titleSmall?.copyWith(
                                            color: AppTheme.primaryColor,
                                            fontWeight: FontWeight.w600,
                                          ),
                                    ),
                                  ],
                                ),
                                const SizedBox(height: 8),
                                Text(
                                  '• Sequential: Phù hợp cho debug và testing\n'
                                  '• Standard: An toàn cho mọi máy, tốc độ tốt\n'
                                  '• Fast: Yêu cầu máy mạnh (16GB+ RAM), tốc độ cao nhất',
                                  style: Theme.of(context).textTheme.bodySmall,
                                ),
                              ],
                            ),
                          ),
                        ],
                      ),
                    ),
                  ),
                ),
              ),
            ),
    );
  }
}
