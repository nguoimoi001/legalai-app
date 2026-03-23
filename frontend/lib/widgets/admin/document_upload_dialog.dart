import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:file_picker/file_picker.dart';
import '../../services/api_service.dart';

class DocumentUploadDialog extends ConsumerStatefulWidget {
  const DocumentUploadDialog({super.key});

  @override
  ConsumerState<DocumentUploadDialog> createState() => _DocumentUploadDialogState();
}

class _DocumentUploadDialogState extends ConsumerState<DocumentUploadDialog> {
  PlatformFile? _selectedFile;
  final _descriptionController = TextEditingController();
  bool _isUploading = false;
  double _uploadProgress = 0.0;

  @override
  void dispose() {
    _descriptionController.dispose();
    super.dispose();
  }

  Future<void> _pickFile() async {
    try {
      final result = await FilePicker.platform.pickFiles(
        type: FileType.custom,
        allowedExtensions: ['pdf', 'docx', 'doc', 'txt'],
        withData: true,
      );

      if (result != null && result.files.isNotEmpty) {
        final file = result.files.first;
        
        // Validate file size (max 50MB)
        if (file.size > 50 * 1024 * 1024) {
          _showError('File quá lớn! Tối đa 50MB.');
          return;
        }
        
        setState(() {
          _selectedFile = file;
        });
      }
    } catch (e) {
      _showError('Lỗi chọn file: $e');
    }
  }

  Future<void> _upload() async {
    if (_selectedFile == null) {
      _showError('Vui lòng chọn file!');
      return;
    }

    setState(() {
      _isUploading = true;
      _uploadProgress = 0.0;
    });

    try {
      final apiService = ref.read(apiServiceProvider);
      
      // Simulate progress (since we can't track actual upload progress easily)
      _simulateProgress();
      
      final response = await apiService.uploadLegalDocument(
        _selectedFile!.bytes!,
        _selectedFile!.name,
        description: _descriptionController.text,
      );

      setState(() {
        _isUploading = false;
        _uploadProgress = 1.0;
      });

      _showSuccess(response['message'] ?? 'Upload thành công!');
      
      // Close dialog after short delay
      await Future.delayed(const Duration(milliseconds: 500));
      if (mounted) {
        Navigator.of(context).pop(true);
      }
    } catch (e) {
      setState(() {
        _isUploading = false;
        _uploadProgress = 0.0;
      });
      _showError('Lỗi upload: $e');
    }
  }

  void _simulateProgress() {
    // Simulate upload progress
    Future.delayed(const Duration(milliseconds: 100), () {
      if (_isUploading && mounted) {
        setState(() {
          _uploadProgress = (_uploadProgress + 0.1).clamp(0.0, 0.9);
        });
        if (_uploadProgress < 0.9) {
          _simulateProgress();
        }
      }
    });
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

  @override
  Widget build(BuildContext context) {
    return AlertDialog(
      title: const Text('📤 Upload văn bản pháp luật'),
      content: SizedBox(
        width: 500,
        child: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // File Picker
            OutlinedButton.icon(
              onPressed: _isUploading ? null : _pickFile,
              icon: const Icon(Icons.attach_file),
              label: Text(_selectedFile == null ? 'Chọn file' : 'Đổi file'),
            ),
            
            if (_selectedFile != null) ...[
              const SizedBox(height: 12),
              Container(
                padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(
                  color: Colors.blue.withOpacity(0.1),
                  borderRadius: BorderRadius.circular(8),
                ),
                child: Row(
                  children: [
                    const Icon(Icons.description, color: Colors.blue),
                    const SizedBox(width: 12),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            _selectedFile!.name,
                            style: const TextStyle(fontWeight: FontWeight.w600),
                          ),
                          Text(
                            '${(_selectedFile!.size / 1024).toStringAsFixed(1)} KB',
                            style: TextStyle(fontSize: 12, color: Colors.grey[600]),
                          ),
                        ],
                      ),
                    ),
                    if (!_isUploading)
                      IconButton(
                        icon: const Icon(Icons.close, size: 18),
                        onPressed: () => setState(() => _selectedFile = null),
                      ),
                  ],
                ),
              ),
            ],
            
            const SizedBox(height: 16),
            
            // Description (optional)
            TextField(
              controller: _descriptionController,
              decoration: const InputDecoration(
                labelText: 'Mô tả (tùy chọn)',
                hintText: 'Ví dụ: Luật PDPD 91/2025',
                border: OutlineInputBorder(),
              ),
              maxLines: 2,
              enabled: !_isUploading,
            ),
            
            const SizedBox(height: 16),
            
            // Info
            Container(
              padding: const EdgeInsets.all(12),
              decoration: BoxDecoration(
                color: Colors.orange.withOpacity(0.1),
                borderRadius: BorderRadius.circular(8),
              ),
              child: Row(
                children: [
                  const Icon(Icons.info_outline, color: Colors.orange, size: 20),
                  const SizedBox(width: 12),
                  Expanded(
                    child: Text(
                      'File PDF/DOCX sẽ được tự động convert sang TXT. Sau khi upload, cần re-index VectorStore.',
                      style: TextStyle(fontSize: 12, color: Colors.grey[700]),
                    ),
                  ),
                ],
              ),
            ),
            
            // Upload Progress
            if (_isUploading) ...[
              const SizedBox(height: 16),
              LinearProgressIndicator(value: _uploadProgress),
              const SizedBox(height: 8),
              Text(
                'Đang upload... ${(_uploadProgress * 100).toInt()}%',
                style: TextStyle(fontSize: 12, color: Colors.grey[600]),
              ),
            ],
          ],
        ),
      ),
      actions: [
        TextButton(
          onPressed: _isUploading ? null : () => Navigator.of(context).pop(false),
          child: const Text('Hủy'),
        ),
        ElevatedButton.icon(
          onPressed: _isUploading ? null : _upload,
          icon: _isUploading
              ? const SizedBox(
                  width: 16,
                  height: 16,
                  child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white),
                )
              : const Icon(Icons.upload),
          label: Text(_isUploading ? 'Đang upload...' : 'Upload'),
        ),
      ],
    );
  }
}
