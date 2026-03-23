import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../core/theme/app_theme.dart';
import '../../services/api_service.dart';
import '../../models/vectorstore_status_model.dart';
import 'reindex_progress_dialog.dart';

class VectorStoreStatusCard extends ConsumerStatefulWidget {
  final VoidCallback? onRefresh;

  const VectorStoreStatusCard({super.key, this.onRefresh});

  @override
  ConsumerState<VectorStoreStatusCard> createState() => _VectorStoreStatusCardState();
}

class _VectorStoreStatusCardState extends ConsumerState<VectorStoreStatusCard> {
  VectorStoreStatusModel? _status;
  bool _isLoading = true;

  @override
  void initState() {
    super.initState();
    _loadStatus();
  }

  Future<void> _loadStatus() async {
    setState(() => _isLoading = true);
    try {
      final apiService = ref.read(apiServiceProvider);
      final response = await apiService.getVectorStoreStatus();
      setState(() {
        _status = VectorStoreStatusModel.fromJson(response);
        _isLoading = false;
      });
    } catch (e) {
      setState(() => _isLoading = false);
      _showError('Lỗi tải status: $e');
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

  Future<void> _triggerReindex() async {
    try {
      final apiService = ref.read(apiServiceProvider);
      final response = await apiService.reindexVectorStore();
      
      final taskId = response['task_id'] as String?;
      
      if (taskId != null) {
        // Show progress dialog
        final result = await showDialog<bool>(
          context: context,
          barrierDismissible: false,
          builder: (ctx) => ReindexProgressDialog(taskId: taskId),
        );
        
        if (result == true) {
          _showSuccess('Re-index hoàn thành!');
          _loadStatus();
          widget.onRefresh?.call();
        }
      }
    } catch (e) {
      if (e.toString().contains('409')) {
        _showError('Re-index đang chạy. Vui lòng đợi!');
      } else {
        _showError('Lỗi re-index: $e');
      }
    }
  }

  Future<void> _ensureVectorStore() async {
    try {
      final apiService = ref.read(apiServiceProvider);
      await apiService.ensureVectorStore();
      _showSuccess('Đã tạo VectorStore!');
      _loadStatus();
    } catch (e) {
      _showError('Lỗi tạo VectorStore: $e');
    }
  }

  @override
  Widget build(BuildContext context) {
    if (_isLoading) {
      return const Card(
        child: Padding(
          padding: EdgeInsets.all(24),
          child: Center(child: CircularProgressIndicator()),
        ),
      );
    }

    if (_status == null) {
      return Card(
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Text('Không thể tải trạng thái VectorStore', style: TextStyle(color: Colors.red)),
        ),
      );
    }

    final status = _status!;
    final healthColor = status.isHealthy
        ? AppTheme.riskLow
        : status.isPartial
            ? Colors.orange
            : status.notCreated
                ? Colors.grey
                : AppTheme.riskHigh;

    return Card(
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Row(
                  children: [
                    Container(
                      width: 12,
                      height: 12,
                      decoration: BoxDecoration(
                        color: healthColor,
                        shape: BoxShape.circle,
                      ),
                    ),
                    const SizedBox(width: 12),
                    Text('VectorStore Status', style: Theme.of(context).textTheme.titleLarge),
                  ],
                ),
                Row(
                  children: [
                    IconButton(
                      icon: const Icon(Icons.refresh),
                      onPressed: _loadStatus,
                      tooltip: 'Làm mới',
                    ),
                    if (status.notCreated)
                      ElevatedButton.icon(
                        onPressed: _ensureVectorStore,
                        icon: const Icon(Icons.add),
                        label: const Text('Tạo VectorStore'),
                        style: ElevatedButton.styleFrom(backgroundColor: Colors.orange),
                      )
                    else
                      ElevatedButton.icon(
                        onPressed: _triggerReindex,
                        icon: const Icon(Icons.sync),
                        label: const Text('Re-index'),
                      ),
                  ],
                ),
              ],
            ),
            const SizedBox(height: 16),
            
            // Status Info
            Row(
              children: [
                Expanded(
                  child: _buildInfoTile('Trạng thái', status.health.toUpperCase(), healthColor),
                ),
                const SizedBox(width: 16),
                Expanded(
                  child: _buildInfoTile(
                    'Tổng chunks',
                    status.metadata?.totalChunks.toString() ?? 'N/A',
                    AppTheme.primaryColor,
                  ),
                ),
                const SizedBox(width: 16),
                Expanded(
                  child: _buildInfoTile(
                    'Kích thước',
                    status.metadata?.totalSizeFormatted ?? 'N/A',
                    AppTheme.primaryColor,
                  ),
                ),
                const SizedBox(width: 16),
                Expanded(
                  child: _buildInfoTile(
                    'Tài liệu',
                    status.metadata?.totalDocuments.toString() ?? 'N/A',
                    AppTheme.primaryColor,
                  ),
                ),
              ],
            ),
            
            if (status.metadata != null) ...[
              const SizedBox(height: 16),
              const Divider(),
              const SizedBox(height: 16),
              
              // Sources
              Text('Nguồn dữ liệu:', style: Theme.of(context).textTheme.titleMedium),
              const SizedBox(height: 8),
              Wrap(
                spacing: 8,
                runSpacing: 8,
                children: status.metadata!.sources.entries.map((entry) {
                  return Chip(
                    label: Text('${entry.key}: ${entry.value} chunks'),
                    backgroundColor: AppTheme.primaryColor.withOpacity(0.1),
                  );
                }).toList(),
              ),
              
              const SizedBox(height: 12),
              Text(
                'Tạo lúc: ${_formatDate(status.metadata!.created)}',
                style: Theme.of(context).textTheme.bodySmall,
              ),
            ],
            
            // Warnings
            if (!status.isHealthy) ...[
              const SizedBox(height: 16),
              Container(
                padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(
                  color: Colors.orange.withOpacity(0.1),
                  borderRadius: BorderRadius.circular(8),
                  border: Border.all(color: Colors.orange),
                ),
                child: Row(
                  children: [
                    const Icon(Icons.warning, color: Colors.orange),
                    const SizedBox(width: 12),
                    Expanded(
                      child: Text(
                        status.notCreated
                            ? 'VectorStore chưa được tạo. Click "Tạo VectorStore" để khởi tạo.'
                            : status.hasError
                                ? 'VectorStore có lỗi. Vui lòng re-index!'
                                : 'VectorStore chưa đầy đủ. Vui lòng re-index!',
                        style: const TextStyle(color: Colors.orange),
                      ),
                    ),
                  ],
                ),
              ),
            ],
          ],
        ),
      ),
    );
  }

  Widget _buildInfoTile(String label, String value, Color color) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: color.withOpacity(0.05),
        borderRadius: BorderRadius.circular(8),
        border: Border.all(color: color.withOpacity(0.2)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(label, style: TextStyle(fontSize: 12, color: Colors.grey[600])),
          const SizedBox(height: 4),
          Text(value, style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold, color: color)),
        ],
      ),
    );
  }

  String _formatDate(String iso) {
    try {
      final dt = DateTime.parse(iso);
      return '${dt.day}/${dt.month}/${dt.year} ${dt.hour}:${dt.minute.toString().padLeft(2, '0')}';
    } catch (_) {
      return iso;
    }
  }
}
