import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../core/theme/app_theme.dart';
import '../../services/api_service.dart';
import '../../models/audit_log_model.dart';

class AuditLogsScreen extends ConsumerStatefulWidget {
  const AuditLogsScreen({super.key});

  @override
  ConsumerState<AuditLogsScreen> createState() => _AuditLogsScreenState();
}

class _AuditLogsScreenState extends ConsumerState<AuditLogsScreen> {
  List<AuditLogModel> _logs = [];
  bool _isLoading = true;
  int _total = 0;
  int _currentPage = 0;
  final int _pageSize = 50;
  
  // Filters
  String? _filterAction;
  String? _filterResourceType;
  DateTime? _startDate;
  DateTime? _endDate;

  @override
  void initState() {
    super.initState();
    _loadLogs();
  }

  Future<void> _loadLogs() async {
    setState(() => _isLoading = true);
    try {
      final apiService = ref.read(apiServiceProvider);
      final response = await apiService.getAuditLogs(
        skip: _currentPage * _pageSize,
        limit: _pageSize,
        action: _filterAction,
        resourceType: _filterResourceType,
        startDate: _startDate?.toIso8601String(),
        endDate: _endDate?.toIso8601String(),
      );
      
      final logsResponse = AuditLogsResponse.fromJson(response);
      
      setState(() {
        _logs = logsResponse.logs;
        _total = logsResponse.total;
        _isLoading = false;
      });
    } catch (e) {
      setState(() => _isLoading = false);
      _showError('Lỗi tải logs: $e');
    }
  }

  void _showError(String msg) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text(msg), backgroundColor: Colors.red),
    );
  }

  void _nextPage() {
    if ((_currentPage + 1) * _pageSize < _total) {
      setState(() => _currentPage++);
      _loadLogs();
    }
  }

  void _previousPage() {
    if (_currentPage > 0) {
      setState(() => _currentPage--);
      _loadLogs();
    }
  }

  void _clearFilters() {
    setState(() {
      _filterAction = null;
      _filterResourceType = null;
      _startDate = null;
      _endDate = null;
      _currentPage = 0;
    });
    _loadLogs();
  }

  Future<void> _showFilterDialog() async {
    String? tempAction = _filterAction;
    String? tempResourceType = _filterResourceType;
    DateTime? tempStartDate = _startDate;
    DateTime? tempEndDate = _endDate;

    final result = await showDialog<bool>(
      context: context,
      builder: (ctx) => StatefulBuilder(
        builder: (context, setDialogState) => AlertDialog(
          title: const Text('🔍 Lọc audit logs'),
          content: SizedBox(
            width: 400,
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                DropdownButtonFormField<String>(
                  value: tempAction,
                  decoration: const InputDecoration(
                    labelText: 'Action',
                    border: OutlineInputBorder(),
                  ),
                  items: const [
                    DropdownMenuItem(value: null, child: Text('Tất cả')),
                    DropdownMenuItem(value: 'upload_legal_document', child: Text('Upload văn bản')),
                    DropdownMenuItem(value: 'delete_legal_document', child: Text('Xóa văn bản')),
                    DropdownMenuItem(value: 'view_legal_documents', child: Text('Xem danh sách')),
                    DropdownMenuItem(value: 'reindex_vectorstore', child: Text('Re-index')),
                    DropdownMenuItem(value: 'view_audit_logs', child: Text('Xem audit logs')),
                  ],
                  onChanged: (value) => setDialogState(() => tempAction = value),
                ),
                const SizedBox(height: 16),
                DropdownButtonFormField<String>(
                  value: tempResourceType,
                  decoration: const InputDecoration(
                    labelText: 'Resource Type',
                    border: OutlineInputBorder(),
                  ),
                  items: const [
                    DropdownMenuItem(value: null, child: Text('Tất cả')),
                    DropdownMenuItem(value: 'legal_document', child: Text('Văn bản pháp luật')),
                    DropdownMenuItem(value: 'vectorstore', child: Text('VectorStore')),
                    DropdownMenuItem(value: 'audit_log', child: Text('Audit Log')),
                  ],
                  onChanged: (value) => setDialogState(() => tempResourceType = value),
                ),
                const SizedBox(height: 16),
                Row(
                  children: [
                    Expanded(
                      child: OutlinedButton.icon(
                        onPressed: () async {
                          final date = await showDatePicker(
                            context: context,
                            initialDate: tempStartDate ?? DateTime.now(),
                            firstDate: DateTime(2020),
                            lastDate: DateTime.now(),
                          );
                          if (date != null) {
                            setDialogState(() => tempStartDate = date);
                          }
                        },
                        icon: const Icon(Icons.calendar_today, size: 16),
                        label: Text(tempStartDate != null
                            ? '${tempStartDate!.day}/${tempStartDate!.month}/${tempStartDate!.year}'
                            : 'Từ ngày'),
                      ),
                    ),
                    const SizedBox(width: 8),
                    Expanded(
                      child: OutlinedButton.icon(
                        onPressed: () async {
                          final date = await showDatePicker(
                            context: context,
                            initialDate: tempEndDate ?? DateTime.now(),
                            firstDate: DateTime(2020),
                            lastDate: DateTime.now(),
                          );
                          if (date != null) {
                            setDialogState(() => tempEndDate = date);
                          }
                        },
                        icon: const Icon(Icons.calendar_today, size: 16),
                        label: Text(tempEndDate != null
                            ? '${tempEndDate!.day}/${tempEndDate!.month}/${tempEndDate!.year}'
                            : 'Đến ngày'),
                      ),
                    ),
                  ],
                ),
              ],
            ),
          ),
          actions: [
            TextButton(
              onPressed: () => Navigator.pop(ctx, false),
              child: const Text('Hủy'),
            ),
            ElevatedButton(
              onPressed: () {
                Navigator.pop(ctx, true);
              },
              child: const Text('Áp dụng'),
            ),
          ],
        ),
      ),
    );

    if (result == true) {
      setState(() {
        _filterAction = tempAction;
        _filterResourceType = tempResourceType;
        _startDate = tempStartDate;
        _endDate = tempEndDate;
        _currentPage = 0;
      });
      _loadLogs();
    }
  }

  @override
  Widget build(BuildContext context) {
    final hasFilters = _filterAction != null || _filterResourceType != null || _startDate != null || _endDate != null;
    final totalPages = (_total / _pageSize).ceil();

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
                Text('Nhật ký hệ thống', style: Theme.of(context).textTheme.displaySmall),
                const SizedBox(height: 4),
                Text('Theo dõi hoạt động và thay đổi', style: Theme.of(context).textTheme.bodyMedium),
              ],
            ),
            Row(
              children: [
                if (hasFilters)
                  OutlinedButton.icon(
                    onPressed: _clearFilters,
                    icon: const Icon(Icons.clear, size: 18),
                    label: const Text('Xóa bộ lọc'),
                  ),
                const SizedBox(width: 8),
                OutlinedButton.icon(
                  onPressed: _showFilterDialog,
                  icon: const Icon(Icons.filter_list, size: 18),
                  label: const Text('Lọc'),
                ),
                const SizedBox(width: 8),
                IconButton(
                  icon: const Icon(Icons.refresh),
                  onPressed: _loadLogs,
                  tooltip: 'Làm mới',
                ),
              ],
            ),
          ],
        ),
        
        const SizedBox(height: 24),
        
        // Active Filters
        if (hasFilters) ...[
          Wrap(
            spacing: 8,
            runSpacing: 8,
            children: [
              if (_filterAction != null)
                Chip(
                  label: Text('Action: $_filterAction'),
                  onDeleted: () {
                    setState(() => _filterAction = null);
                    _loadLogs();
                  },
                ),
              if (_filterResourceType != null)
                Chip(
                  label: Text('Type: $_filterResourceType'),
                  onDeleted: () {
                    setState(() => _filterResourceType = null);
                    _loadLogs();
                  },
                ),
              if (_startDate != null)
                Chip(
                  label: Text('Từ: ${_startDate!.day}/${_startDate!.month}/${_startDate!.year}'),
                  onDeleted: () {
                    setState(() => _startDate = null);
                    _loadLogs();
                  },
                ),
              if (_endDate != null)
                Chip(
                  label: Text('Đến: ${_endDate!.day}/${_endDate!.month}/${_endDate!.year}'),
                  onDeleted: () {
                    setState(() => _endDate = null);
                    _loadLogs();
                  },
                ),
            ],
          ),
          const SizedBox(height: 16),
        ],
        
        // Logs Table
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
                      Text('Audit Logs ($_total)', style: Theme.of(context).textTheme.titleLarge),
                      Row(
                        children: [
                          Text('Trang ${_currentPage + 1}/$totalPages', 
                              style: Theme.of(context).textTheme.bodyMedium),
                          const SizedBox(width: 16),
                          IconButton(
                            icon: const Icon(Icons.chevron_left),
                            onPressed: _currentPage > 0 ? _previousPage : null,
                          ),
                          IconButton(
                            icon: const Icon(Icons.chevron_right),
                            onPressed: (_currentPage + 1) * _pageSize < _total ? _nextPage : null,
                          ),
                        ],
                      ),
                    ],
                  ),
                  const SizedBox(height: 16),
                  Expanded(
                    child: _isLoading
                        ? const Center(child: CircularProgressIndicator())
                        : _logs.isEmpty
                            ? Center(
                                child: Column(
                                  mainAxisAlignment: MainAxisAlignment.center,
                                  children: [
                                    Icon(Icons.history, size: 64, color: Colors.grey[400]),
                                    const SizedBox(height: 16),
                                    Text('Không có logs', style: TextStyle(color: Colors.grey[600])),
                                  ],
                                ),
                              )
                            : SingleChildScrollView(
                                child: DataTable(
                                  columns: const [
                                    DataColumn(label: Text('Thời gian')),
                                    DataColumn(label: Text('User')),
                                    DataColumn(label: Text('Action')),
                                    DataColumn(label: Text('Resource')),
                                    DataColumn(label: Text('Chi tiết')),
                                  ],
                                  rows: _logs.map((log) => _buildLogRow(log)).toList(),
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

  DataRow _buildLogRow(AuditLogModel log) {
    String formatDate(String iso) {
      try {
        final dt = DateTime.parse(iso);
        return '${dt.day}/${dt.month}/${dt.year} ${dt.hour}:${dt.minute.toString().padLeft(2, '0')}';
      } catch (_) {
        return iso;
      }
    }

    Color getActionColor(String action) {
      if (action.contains('delete')) return AppTheme.riskHigh;
      if (action.contains('upload') || action.contains('create')) return AppTheme.riskLow;
      if (action.contains('update') || action.contains('reindex')) return AppTheme.riskMedium;
      return AppTheme.primaryColor;
    }

    return DataRow(
      cells: [
        DataCell(Text(formatDate(log.createdAt))),
        DataCell(
          Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              Text(log.userEmail, style: const TextStyle(fontWeight: FontWeight.w600)),
              Text(log.userId, style: TextStyle(fontSize: 10, color: Colors.grey[600])),
            ],
          ),
        ),
        DataCell(
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
            decoration: BoxDecoration(
              color: getActionColor(log.action).withOpacity(0.1),
              borderRadius: BorderRadius.circular(4),
            ),
            child: Text(
              log.actionText,
              style: TextStyle(
                color: getActionColor(log.action),
                fontWeight: FontWeight.w600,
                fontSize: 12,
              ),
            ),
          ),
        ),
        DataCell(
          Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              Text(log.resourceTypeText, style: const TextStyle(fontWeight: FontWeight.w600)),
              if (log.resourceId != null)
                Text(log.resourceId!, style: TextStyle(fontSize: 10, color: Colors.grey[600])),
            ],
          ),
        ),
        DataCell(
          IconButton(
            icon: const Icon(Icons.info_outline, size: 18),
            onPressed: () => _showDetailsDialog(log),
            tooltip: 'Xem chi tiết',
          ),
        ),
      ],
    );
  }

  void _showDetailsDialog(AuditLogModel log) {
    showDialog(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('Chi tiết Audit Log'),
        content: SizedBox(
          width: 500,
          child: SingleChildScrollView(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                _buildDetailRow('ID', log.id),
                _buildDetailRow('User Email', log.userEmail),
                _buildDetailRow('User ID', log.userId),
                _buildDetailRow('Action', log.actionText),
                _buildDetailRow('Resource Type', log.resourceTypeText),
                if (log.resourceId != null) _buildDetailRow('Resource ID', log.resourceId!),
                if (log.ipAddress != null) _buildDetailRow('IP Address', log.ipAddress!),
                _buildDetailRow('Created At', log.createdAt),
                
                if (log.details != null && log.details!.isNotEmpty) ...[
                  const SizedBox(height: 16),
                  const Text('Details:', style: TextStyle(fontWeight: FontWeight.bold)),
                  const SizedBox(height: 8),
                  Container(
                    padding: const EdgeInsets.all(12),
                    decoration: BoxDecoration(
                      color: Colors.grey[100],
                      borderRadius: BorderRadius.circular(8),
                    ),
                    child: SelectableText(
                      _formatJson(log.details!),
                      style: const TextStyle(fontFamily: 'monospace', fontSize: 12),
                    ),
                  ),
                ],
              ],
            ),
          ),
        ),
        actions: [
          ElevatedButton(
            onPressed: () => Navigator.pop(ctx),
            child: const Text('Đóng'),
          ),
        ],
      ),
    );
  }

  Widget _buildDetailRow(String label, String value) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 8),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          SizedBox(
            width: 120,
            child: Text('$label:', style: const TextStyle(fontWeight: FontWeight.w600)),
          ),
          Expanded(
            child: SelectableText(value),
          ),
        ],
      ),
    );
  }

  String _formatJson(Map<String, dynamic> json) {
    return json.entries.map((e) => '${e.key}: ${e.value}').join('\n');
  }
}
