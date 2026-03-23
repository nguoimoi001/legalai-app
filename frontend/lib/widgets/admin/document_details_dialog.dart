import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../services/api_service.dart';
import '../../models/legal_document_model.dart';
import '../../core/theme/app_theme.dart';

class DocumentDetailsDialog extends ConsumerStatefulWidget {
  final String docId;

  const DocumentDetailsDialog({super.key, required this.docId});

  @override
  ConsumerState<DocumentDetailsDialog> createState() => _DocumentDetailsDialogState();
}

class _DocumentDetailsDialogState extends ConsumerState<DocumentDetailsDialog> {
  LegalDocumentDetailModel? _document;
  bool _isLoading = true;

  @override
  void initState() {
    super.initState();
    _loadDocument();
  }

  Future<void> _loadDocument() async {
    setState(() => _isLoading = true);
    try {
      final apiService = ref.read(apiServiceProvider);
      final response = await apiService.getLegalDocument(widget.docId);
      
      setState(() {
        _document = LegalDocumentDetailModel.fromJson(response);
        _isLoading = false;
      });
    } catch (e) {
      setState(() => _isLoading = false);
      _showError('Lỗi tải chi tiết: $e');
    }
  }

  void _showError(String msg) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text(msg), backgroundColor: Colors.red),
    );
  }

  String _formatFileSize(int bytes) {
    if (bytes < 1024) return '$bytes B';
    if (bytes < 1024 * 1024) return '${(bytes / 1024).toStringAsFixed(1)} KB';
    return '${(bytes / (1024 * 1024)).toStringAsFixed(1)} MB';
  }

  String _formatDate(String iso) {
    try {
      final dt = DateTime.parse(iso);
      return '${dt.day}/${dt.month}/${dt.year} ${dt.hour}:${dt.minute.toString().padLeft(2, '0')}';
    } catch (_) {
      return iso;
    }
  }

  @override
  Widget build(BuildContext context) {
    return AlertDialog(
      title: Row(
        children: [
          const Icon(Icons.description, color: AppTheme.primaryColor),
          const SizedBox(width: 12),
          const Expanded(child: Text('Chi tiết văn bản')),
          IconButton(
            icon: const Icon(Icons.close),
            onPressed: () => Navigator.of(context).pop(),
          ),
        ],
      ),
      content: SizedBox(
        width: 700,
        height: 600,
        child: _isLoading
            ? const Center(child: CircularProgressIndicator())
            : _document == null
                ? const Center(child: Text('Không tìm thấy văn bản'))
                : SingleChildScrollView(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        // Metadata
                        _buildInfoRow('Tên file', _document!.filename),
                        _buildInfoRow('Đường dẫn', _document!.filePath),
                        _buildInfoRow('Kích thước', _formatFileSize(_document!.fileSize)),
                        _buildInfoRow('Độ dài text', '${_document!.textLength} ký tự'),
                        _buildInfoRow('Ngày upload', _formatDate(_document!.uploadDate)),
                        _buildInfoRow('Sửa đổi cuối', _formatDate(_document!.lastModified)),
                        _buildInfoRow(
                          'Trạng thái',
                          _document!.status == 'indexed' ? 'Đã index' : 'Chờ index',
                        ),
                        
                        const SizedBox(height: 24),
                        const Divider(),
                        const SizedBox(height: 16),
                        
                        // Text Preview
                        Text(
                          'Nội dung (preview)',
                          style: Theme.of(context).textTheme.titleMedium?.copyWith(
                            fontWeight: FontWeight.bold,
                          ),
                        ),
                        const SizedBox(height: 12),
                        Container(
                          padding: const EdgeInsets.all(16),
                          decoration: BoxDecoration(
                            color: Colors.grey[100],
                            borderRadius: BorderRadius.circular(8),
                            border: Border.all(color: Colors.grey[300]!),
                          ),
                          constraints: const BoxConstraints(maxHeight: 300),
                          child: SingleChildScrollView(
                            child: SelectableText(
                              _document!.textPreview,
                              style: const TextStyle(
                                fontFamily: 'monospace',
                                fontSize: 12,
                                height: 1.5,
                              ),
                            ),
                          ),
                        ),
                        
                        if (_document!.textLength > 5000) ...[
                          const SizedBox(height: 8),
                          Text(
                            'Hiển thị 5,000 ký tự đầu tiên. Tổng: ${_document!.textLength} ký tự.',
                            style: TextStyle(fontSize: 11, color: Colors.grey[600]),
                          ),
                        ],
                      ],
                    ),
                  ),
      ),
      actions: [
        ElevatedButton(
          onPressed: () => Navigator.of(context).pop(),
          child: const Text('Đóng'),
        ),
      ],
    );
  }

  Widget _buildInfoRow(String label, String value) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 12),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          SizedBox(
            width: 120,
            child: Text(
              '$label:',
              style: TextStyle(
                fontWeight: FontWeight.w600,
                color: Colors.grey[700],
              ),
            ),
          ),
          Expanded(
            child: SelectableText(
              value,
              style: const TextStyle(fontWeight: FontWeight.w500),
            ),
          ),
        ],
      ),
    );
  }
}
