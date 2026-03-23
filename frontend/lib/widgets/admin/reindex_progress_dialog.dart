import 'dart:async';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../services/api_service.dart';
import '../../models/reindex_progress_model.dart';

class ReindexProgressDialog extends ConsumerStatefulWidget {
  final String taskId;

  const ReindexProgressDialog({super.key, required this.taskId});

  @override
  ConsumerState<ReindexProgressDialog> createState() => _ReindexProgressDialogState();
}

class _ReindexProgressDialogState extends ConsumerState<ReindexProgressDialog> {
  ReindexProgressModel? _progress;
  Timer? _pollTimer;
  bool _canDismiss = false;

  @override
  void initState() {
    super.initState();
    _startPolling();
  }

  @override
  void dispose() {
    _pollTimer?.cancel();
    super.dispose();
  }

  void _startPolling() {
    _pollProgress();
    _pollTimer = Timer.periodic(const Duration(seconds: 2), (_) {
      _pollProgress();
    });
  }

  Future<void> _pollProgress() async {
    try {
      final apiService = ref.read(apiServiceProvider);
      final response = await apiService.getReindexProgress(widget.taskId);
      
      final progress = ReindexProgressModel.fromJson(response);
      
      setState(() {
        _progress = progress;
      });

      // Stop polling if completed or failed
      if (progress.isCompleted || progress.isFailed) {
        _pollTimer?.cancel();
        setState(() {
          _canDismiss = true;
        });
        
        // Auto-close after 2 seconds if completed
        if (progress.isCompleted) {
          await Future.delayed(const Duration(seconds: 2));
          if (mounted) {
            Navigator.of(context).pop(true);
          }
        }
      }
    } catch (e) {
      // Continue polling even on error
      print('Poll error: $e');
    }
  }

  @override
  Widget build(BuildContext context) {
    final progress = _progress;

    return WillPopScope(
      onWillPop: () async => _canDismiss,
      child: AlertDialog(
        title: Row(
          children: [
            const Icon(Icons.sync, color: Colors.blue),
            const SizedBox(width: 12),
            const Text('Re-indexing VectorStore'),
          ],
        ),
        content: SizedBox(
          width: 400,
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              if (progress == null) ...[
                const Center(child: CircularProgressIndicator()),
                const SizedBox(height: 16),
                const Center(child: Text('Đang khởi động...')),
              ] else ...[
                // Progress Bar
                LinearProgressIndicator(
                  value: progress.progress / 100,
                  minHeight: 8,
                  backgroundColor: Colors.grey[200],
                  valueColor: AlwaysStoppedAnimation<Color>(
                    progress.isCompleted
                        ? Colors.green
                        : progress.isFailed
                            ? Colors.red
                            : Colors.blue,
                  ),
                ),
                const SizedBox(height: 16),
                
                // Status
                Row(
                  mainAxisAlignment: MainAxisAlignment.spaceBetween,
                  children: [
                    Text(
                      progress.statusText,
                      style: TextStyle(
                        fontWeight: FontWeight.w600,
                        color: progress.isCompleted
                            ? Colors.green
                            : progress.isFailed
                                ? Colors.red
                                : Colors.blue,
                      ),
                    ),
                    Text(
                      '${progress.progress}%',
                      style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 18),
                    ),
                  ],
                ),
                
                const SizedBox(height: 12),
                
                // Progress Text
                Text(
                  progress.progressText,
                  style: TextStyle(color: Colors.grey[600]),
                ),
                
                if (progress.currentDocument != null) ...[
                  const SizedBox(height: 8),
                  Text(
                    'Đang xử lý: ${progress.currentDocument}',
                    style: TextStyle(fontSize: 12, color: Colors.grey[600]),
                  ),
                ],
                
                // Error Message
                if (progress.isFailed && progress.errorMessage != null) ...[
                  const SizedBox(height: 16),
                  Container(
                    padding: const EdgeInsets.all(12),
                    decoration: BoxDecoration(
                      color: Colors.red.withOpacity(0.1),
                      borderRadius: BorderRadius.circular(8),
                      border: Border.all(color: Colors.red),
                    ),
                    child: Row(
                      children: [
                        const Icon(Icons.error, color: Colors.red, size: 20),
                        const SizedBox(width: 12),
                        Expanded(
                          child: Text(
                            progress.errorMessage!,
                            style: const TextStyle(color: Colors.red, fontSize: 12),
                          ),
                        ),
                      ],
                    ),
                  ),
                ],
                
                // Success Message
                if (progress.isCompleted) ...[
                  const SizedBox(height: 16),
                  Container(
                    padding: const EdgeInsets.all(12),
                    decoration: BoxDecoration(
                      color: Colors.green.withOpacity(0.1),
                      borderRadius: BorderRadius.circular(8),
                      border: Border.all(color: Colors.green),
                    ),
                    child: const Row(
                      children: [
                        Icon(Icons.check_circle, color: Colors.green, size: 20),
                        SizedBox(width: 12),
                        Expanded(
                          child: Text(
                            'Re-index hoàn thành! VectorStore đã được cập nhật.',
                            style: TextStyle(color: Colors.green, fontSize: 12),
                          ),
                        ),
                      ],
                    ),
                  ),
                ],
              ],
            ],
          ),
        ),
        actions: [
          if (_canDismiss)
            ElevatedButton(
              onPressed: () => Navigator.of(context).pop(progress?.isCompleted ?? false),
              child: const Text('Đóng'),
            )
          else
            TextButton(
              onPressed: () {
                // Allow dismissing but process continues in background
                Navigator.of(context).pop(false);
              },
              child: const Text('Chạy nền'),
            ),
        ],
      ),
    );
  }

  void _showError(String msg) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text(msg), backgroundColor: Colors.red),
    );
  }
}
