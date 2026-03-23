import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../services/api_service.dart';
import 'package:file_picker/file_picker.dart';

/// Trang quản lý Văn bản Pháp luật (Knowledge Base)
class LegalDocsPage extends ConsumerStatefulWidget {
  const LegalDocsPage({super.key});

  @override
  ConsumerState<LegalDocsPage> createState() => _LegalDocsPageState();
}

class _LegalDocsPageState extends ConsumerState<LegalDocsPage> {
  List<dynamic> _documents = [];
  bool _isLoading = true;
  String? _vectorstoreStatus;
  String? _lastIndexed;
  bool _isReindexing = false;

  @override
  void initState() {
    super.initState();
    _loadDocuments();
  }

  Future<void> _loadDocuments() async {
    setState(() => _isLoading = true);
    try {
      final apiService = ref.read(apiServiceProvider);
      final response = await apiService.get('/api/admin/legal-docs');
      
      setState(() {
        _documents = response['documents'] ?? [];
        _vectorstoreStatus = response['vectorstore_status'];
        _lastIndexed = response['last_indexed'];
        _isLoading = false;
      });
    } catch (e) {
      setState(() => _isLoading = false);
      _showError('Lỗi tải danh sách: $e');
    }
  }

  Future<void> _uploadDocument() async {
    try {
      FilePickerResult? result = await FilePicker.platform.pickFiles(
        type: FileType.custom,
        allowedExtensions: ['txt', 'pdf', 'docx', 'doc'],
        withData: true,
      );

      if (result != null && result.files.single.bytes != null) {
        final file = result.files.single;
        
        setState(() => _isLoading = true);
        
        final apiService = ref.read(apiServiceProvider);
        await apiService.uploadFile(
          '/api/admin/legal-docs/upload',
          file.bytes!,
          file.name,
        );
        
        _showSuccess('Đã upload: ${file.name}');
        _loadDocuments();
      }
    } catch (e) {
      setState(() => _isLoading = false);
      _showError('Lỗi upload: $e');
    }
  }

  Future<void> _deleteDocument(String docId, String filename) async {
    final confirm = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Xác nhận xóa'),
        content: Text('Bạn có chắc muốn xóa "$filename"?'),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context, false),
            child: const Text('Hủy'),
          ),
          ElevatedButton(
            onPressed: () => Navigator.pop(context, true),
            style: ElevatedButton.styleFrom(backgroundColor: Colors.red),
            child: const Text('Xóa'),
          ),
        ],
      ),
    );

    if (confirm == true) {
      try {
        final apiService = ref.read(apiServiceProvider);
        await apiService.delete('/api/admin/legal-docs/$docId');
        _showSuccess('Đã xóa: $filename');
        _loadDocuments();
      } catch (e) {
        _showError('Lỗi xóa: $e');
      }
    }
  }

  Future<void> _reindexVectorstore() async {
    final confirm = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('⚠️ Re-index VectorStore'),
        content: const Text(
          'Quá trình này sẽ:\n'
          '• Xóa VectorStore cũ\n'
          '• Tạo index mới từ tất cả văn bản\n'
          '• Có thể mất vài phút\n\n'
          'Bạn có muốn tiếp tục?'
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context, false),
            child: const Text('Hủy'),
          ),
          ElevatedButton(
            onPressed: () => Navigator.pop(context, true),
            style: ElevatedButton.styleFrom(backgroundColor: Colors.orange),
            child: const Text('Re-index'),
          ),
        ],
      ),
    );

    if (confirm == true) {
      setState(() => _isReindexing = true);
      try {
        final apiService = ref.read(apiServiceProvider);
        await apiService.post('/api/admin/legal-docs/reindex', body: {});
        _showSuccess('Đang re-index trong background. Vui lòng đợi...');
        
        // Poll status sau 5 giây
        Future.delayed(const Duration(seconds: 5), _loadDocuments);
      } catch (e) {
        _showError('Lỗi re-index: $e');
      } finally {
        setState(() => _isReindexing = false);
      }
    }
  }

  void _showError(String message) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text(message), backgroundColor: Colors.red),
    );
  }

  void _showSuccess(String message) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text(message), backgroundColor: Colors.green),
    );
  }

  String _formatFileSize(int bytes) {
    if (bytes < 1024) return '$bytes B';
    if (bytes < 1024 * 1024) return '${(bytes / 1024).toStringAsFixed(1)} KB';
    return '${(bytes / (1024 * 1024)).toStringAsFixed(1)} MB';
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('📚 Quản lý Văn bản Pháp luật'),
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh),
            onPressed: _loadDocuments,
            tooltip: 'Làm mới',
          ),
        ],
      ),
      body: Column(
        children: [
          // Header với thông tin VectorStore
          _buildVectorStoreStatus(),
          
          // Danh sách văn bản
          Expanded(
            child: _isLoading
                ? const Center(child: CircularProgressIndicator())
                : _documents.isEmpty
                    ? _buildEmptyState()
                    : _buildDocumentList(),
          ),
        ],
      ),
      floatingActionButton: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          // Nút Re-index
          FloatingActionButton.extended(
            heroTag: 'reindex',
            onPressed: _isReindexing ? null : _reindexVectorstore,
            backgroundColor: Colors.orange,
            icon: _isReindexing 
                ? const SizedBox(
                    width: 20,
                    height: 20,
                    child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white),
                  )
                : const Icon(Icons.sync),
            label: Text(_isReindexing ? 'Đang index...' : 'Re-index'),
          ),
          const SizedBox(height: 12),
          // Nút Upload
          FloatingActionButton.extended(
            heroTag: 'upload',
            onPressed: _uploadDocument,
            icon: const Icon(Icons.upload_file),
            label: const Text('Upload văn bản'),
          ),
        ],
      ),
    );
  }

  Widget _buildVectorStoreStatus() {
    Color statusColor;
    String statusText;
    IconData statusIcon;

    switch (_vectorstoreStatus) {
      case 'ready':
        statusColor = Colors.green;
        statusText = 'VectorStore: Sẵn sàng';
        statusIcon = Icons.check_circle;
        break;
      case 'not_created':
        statusColor = Colors.red;
        statusText = 'VectorStore: Chưa tạo';
        statusIcon = Icons.error;
        break;
      default:
        statusColor = Colors.grey;
        statusText = 'VectorStore: Unknown';
        statusIcon = Icons.help;
    }

    return Container(
      padding: const EdgeInsets.all(16),
      color: statusColor.withOpacity(0.1),
      child: Row(
        children: [
          Icon(statusIcon, color: statusColor),
          const SizedBox(width: 8),
          Text(
            statusText,
            style: TextStyle(fontWeight: FontWeight.bold, color: statusColor),
          ),
          const Spacer(),
          if (_lastIndexed != null)
            Text(
              'Cập nhật: ${_formatDateTime(_lastIndexed!)}',
              style: TextStyle(color: Colors.grey[600], fontSize: 12),
            ),
          const SizedBox(width: 16),
          Chip(
            label: Text('${_documents.length} văn bản'),
            backgroundColor: Colors.blue.withOpacity(0.1),
          ),
        ],
      ),
    );
  }

  String _formatDateTime(String isoString) {
    try {
      final dt = DateTime.parse(isoString);
      return '${dt.day}/${dt.month}/${dt.year} ${dt.hour}:${dt.minute.toString().padLeft(2, '0')}';
    } catch (e) {
      return isoString;
    }
  }

  Widget _buildEmptyState() {
    return Center(
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          Icon(Icons.folder_open, size: 80, color: Colors.grey[400]),
          const SizedBox(height: 16),
          Text(
            'Chưa có văn bản pháp luật nào',
            style: TextStyle(fontSize: 18, color: Colors.grey[600]),
          ),
          const SizedBox(height: 8),
          const Text('Upload văn bản TXT/PDF/DOCX để bắt đầu'),
          const SizedBox(height: 24),
          ElevatedButton.icon(
            onPressed: _uploadDocument,
            icon: const Icon(Icons.upload_file),
            label: const Text('Upload văn bản đầu tiên'),
          ),
        ],
      ),
    );
  }

  Widget _buildDocumentList() {
    return ListView.builder(
      padding: const EdgeInsets.all(16),
      itemCount: _documents.length,
      itemBuilder: (context, index) {
        final doc = _documents[index];
        return Card(
          margin: const EdgeInsets.only(bottom: 12),
          child: ListTile(
            leading: _getFileIcon(doc['filename']),
            title: Text(
              doc['filename'],
              style: const TextStyle(fontWeight: FontWeight.w500),
            ),
            subtitle: Text(
              '${_formatFileSize(doc['file_size'])} • ${_formatDateTime(doc['upload_date'])}',
            ),
            trailing: Row(
              mainAxisSize: MainAxisSize.min,
              children: [
                Chip(
                  label: Text(
                    doc['status'] == 'indexed' ? 'Đã index' : 'Chờ index',
                    style: const TextStyle(fontSize: 12),
                  ),
                  backgroundColor: doc['status'] == 'indexed'
                      ? Colors.green.withOpacity(0.2)
                      : Colors.orange.withOpacity(0.2),
                ),
                const SizedBox(width: 8),
                IconButton(
                  icon: const Icon(Icons.delete, color: Colors.red),
                  onPressed: () => _deleteDocument(doc['id'], doc['filename']),
                  tooltip: 'Xóa',
                ),
              ],
            ),
          ),
        );
      },
    );
  }

  Widget _getFileIcon(String filename) {
    final ext = filename.split('.').last.toLowerCase();
    IconData icon;
    Color color;

    switch (ext) {
      case 'pdf':
        icon = Icons.picture_as_pdf;
        color = Colors.red;
        break;
      case 'docx':
      case 'doc':
        icon = Icons.description;
        color = Colors.blue;
        break;
      default:
        icon = Icons.article;
        color = Colors.grey;
    }

    return CircleAvatar(
      backgroundColor: color.withOpacity(0.1),
      child: Icon(icon, color: color),
    );
  }
}
