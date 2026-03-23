import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../core/theme/app_theme.dart';
import '../../services/api_service.dart';
import '../../models/legal_document_model.dart';
import '../../widgets/admin/document_upload_dialog.dart';
import '../../widgets/admin/vectorstore_status_card.dart';
import '../../widgets/admin/document_details_dialog.dart';

class LegalDocsScreen extends ConsumerStatefulWidget {
  const LegalDocsScreen({super.key});

  @override
  ConsumerState<LegalDocsScreen> createState() => _LegalDocsScreenState();
}

class _LegalDocsScreenState extends ConsumerState<LegalDocsScreen> {
  List<LegalDocumentModel> _documents = [];
  List<LegalDocumentModel> _filteredDocuments = [];
  bool _isLoading = true;
  String _searchQuery = '';
  String _vectorstoreStatus = 'unknown';
  String? _lastIndexed;

  @override
  void initState() {
    super.initState();
    _loadDocuments();
  }

  Future<void> _loadDocuments() async {
    setState(() => _isLoading = true);
    try {
      final apiService = ref.read(apiServiceProvider);
      final response = await apiService.getLegalDocuments();
      
      final listResponse = LegalDocsListResponse.fromJson(response);
      
      setState(() {
        _documents = listResponse.documents;
        _filteredDocuments = listResponse.documents;
        _vectorstoreStatus = listResponse.vectorstoreStatus;
        _lastIndexed = listResponse.lastIndexed;
        _isLoading = false;
      });
    } catch (e) {
      setState(() => _isLoading = false);
      _showError('Lỗi tải dữ liệu: $e');
    }
  }

  void _filterDocuments(String query) {
    setState(() {
      _searchQuery = query;
      if (query.isEmpty) {
        _filteredDocuments = _documents;
      } else {
        _filteredDocuments = _documents
            .where((doc) => doc.filename.toLowerCase().contains(query.toLowerCase()))
            .toList();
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

  Future<void> _showUploadDialog() async {
    final result = await showDialog<bool>(
      context: context,
      builder: (ctx) => const DocumentUploadDialog(),
    );
    
    if (result == true) {
      _loadDocuments();
    }
  }

  Future<void> _showDocumentDetails(String docId) async {
    await showDialog(
      context: context,
      builder: (ctx) => DocumentDetailsDialog(docId: docId),
    );
  }

  Future<void> _deleteDocument(String docId, String filename) async {
    final confirm = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('⚠️ Xóa văn bản'),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text('Bạn có chắc muốn xóa "$filename"?'),
            const SizedBox(height: 8),
            const Text(
              'Lưu ý: Cần re-index VectorStore sau khi xóa!',
              style: TextStyle(color: Colors.orange, fontSize: 12),
            ),
          ],
        ),
        actions: [
          TextButton(onPressed: () => Navigator.pop(ctx, false), child: const Text('Hủy')),
          ElevatedButton(
            onPressed: () => Navigator.pop(ctx, true),
            style: ElevatedButton.styleFrom(backgroundColor: Colors.red),
            child: const Text('XÓA'),
          ),
        ],
      ),
    );

    if (confirm == true) {
      try {
        final apiService = ref.read(apiServiceProvider);
        await apiService.deleteLegalDocument(docId);
        _showSuccess('Đã xóa $filename');
        _loadDocuments();
      } catch (e) {
        _showError('Lỗi xóa: $e');
      }
    }
  }

  @override
  Widget build(BuildContext context) {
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
                Text('Quản lý văn bản pháp luật', style: Theme.of(context).textTheme.displaySmall),
                const SizedBox(height: 4),
                Text('Quản lý knowledge base cho hệ thống RAG', style: Theme.of(context).textTheme.bodyMedium),
              ],
            ),
            Row(
              children: [
                IconButton(icon: const Icon(Icons.refresh), onPressed: _loadDocuments, tooltip: 'Làm mới'),
                const SizedBox(width: 8),
                ElevatedButton.icon(
                  onPressed: _showUploadDialog,
                  icon: const Icon(Icons.upload_file),
                  label: const Text('Upload văn bản'),
                ),
              ],
            ),
          ],
        ),
        
        const SizedBox(height: 24),
        
        // VectorStore Status Card
        VectorStoreStatusCard(onRefresh: _loadDocuments),
        
        const SizedBox(height: 24),
        
        // Documents Table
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
                      Text('Danh sách văn bản (${_filteredDocuments.length})', 
                          style: Theme.of(context).textTheme.titleLarge),
                      SizedBox(
                        width: 300,
                        child: TextField(
                          decoration: const InputDecoration(
                            hintText: 'Tìm kiếm văn bản...',
                            prefixIcon: Icon(Icons.search),
                            border: OutlineInputBorder(),
                            contentPadding: EdgeInsets.symmetric(horizontal: 16, vertical: 12),
                          ),
                          onChanged: _filterDocuments,
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 16),
                  Expanded(
                    child: _filteredDocuments.isEmpty
                        ? Center(
                            child: Column(
                              mainAxisAlignment: MainAxisAlignment.center,
                              children: [
                                Icon(Icons.description_outlined, size: 64, color: Colors.grey[400]),
                                const SizedBox(height: 16),
                                Text(
                                  _searchQuery.isEmpty 
                                      ? 'Chưa có văn bản nào. Upload để bắt đầu!'
                                      : 'Không tìm thấy văn bản phù hợp',
                                  style: TextStyle(color: Colors.grey[600]),
                                ),
                              ],
                            ),
                          )
                        : SingleChildScrollView(
                            child: DataTable(
                              columns: const [
                                DataColumn(label: Text('Tên file')),
                                DataColumn(label: Text('Kích thước')),
                                DataColumn(label: Text('Ngày upload')),
                                DataColumn(label: Text('Trạng thái')),
                                DataColumn(label: Text('Thao tác')),
                              ],
                              rows: _filteredDocuments.map((doc) => _buildDocumentRow(doc)).toList(),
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

  DataRow _buildDocumentRow(LegalDocumentModel doc) {
    String formatDate(String iso) {
      try {
        final dt = DateTime.parse(iso);
        return '${dt.day}/${dt.month}/${dt.year} ${dt.hour}:${dt.minute.toString().padLeft(2, '0')}';
      } catch (_) {
        return iso;
      }
    }

    return DataRow(
      cells: [
        DataCell(
          InkWell(
            onTap: () => _showDocumentDetails(doc.id),
            child: Text(
              doc.filename,
              style: const TextStyle(color: AppTheme.primaryColor, decoration: TextDecoration.underline),
            ),
          ),
        ),
        DataCell(Text(doc.fileSizeFormatted)),
        DataCell(Text(formatDate(doc.uploadDate))),
        DataCell(
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
            decoration: BoxDecoration(
              color: doc.status == 'indexed' ? AppTheme.riskLow.withOpacity(0.1) : Colors.orange.withOpacity(0.1),
              borderRadius: BorderRadius.circular(4),
            ),
            child: Text(
              doc.status == 'indexed' ? 'Đã index' : 'Chờ index',
              style: TextStyle(
                color: doc.status == 'indexed' ? AppTheme.riskLow : Colors.orange,
                fontWeight: FontWeight.w600,
                fontSize: 12,
              ),
            ),
          ),
        ),
        DataCell(
          Row(
            mainAxisSize: MainAxisSize.min,
            children: [
              IconButton(
                icon: const Icon(Icons.visibility, size: 18),
                onPressed: () => _showDocumentDetails(doc.id),
                tooltip: 'Xem chi tiết',
              ),
              IconButton(
                icon: const Icon(Icons.delete, size: 18, color: Colors.red),
                onPressed: () => _deleteDocument(doc.id, doc.filename),
                tooltip: 'Xóa văn bản',
              ),
            ],
          ),
        ),
      ],
    );
  }
}
