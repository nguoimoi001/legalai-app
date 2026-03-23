import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'dart:html' as html;
import '../../core/theme/app_theme.dart';
import '../../services/api_service.dart';
import '../../providers/auth_provider.dart';

class ReportScreen extends ConsumerStatefulWidget {
  final String contractId;

  const ReportScreen({super.key, required this.contractId});

  @override
  ConsumerState<ReportScreen> createState() => _ReportScreenState();
}

class _ReportScreenState extends ConsumerState<ReportScreen> {
  String _selectedFormat = 'pdf';
  bool _includeSummary = true;
  bool _includeDetails = true;
  bool _includeCharts = true;
  bool _isExporting = false;

  Future<void> _exportReport() async {
    setState(() => _isExporting = true);
    
    try {
      final apiService = ref.read(apiServiceProvider);
      final endpoint = _selectedFormat == 'pdf' 
          ? '/api/contracts/${widget.contractId}/export/pdf'
          : '/api/contracts/${widget.contractId}/export/excel';
      
      // Show loading
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Row(
              children: [
                const SizedBox(
                  width: 20,
                  height: 20,
                  child: CircularProgressIndicator(strokeWidth: 2),
                ),
                const SizedBox(width: 12),
                Text('Đang tạo báo cáo ${_selectedFormat.toUpperCase()}...'),
              ],
            ),
            duration: const Duration(seconds: 30),
          ),
        );
      }
      
      // Download file
      final response = await apiService.downloadFile(endpoint);
      
      if (response != null) {
        // Create blob and download
        final blob = html.Blob([response]);
        final url = html.Url.createObjectUrlFromBlob(blob);
        final anchor = html.AnchorElement(href: url)
          ..setAttribute('download', 'bao_cao_${widget.contractId}.${_selectedFormat == 'pdf' ? 'pdf' : 'xlsx'}')
          ..click();
        html.Url.revokeObjectUrl(url);
        
        if (mounted) {
          ScaffoldMessenger.of(context).clearSnackBars();
          ScaffoldMessenger.of(context).showSnackBar(
            SnackBar(
              content: Row(
                children: [
                  const Icon(Icons.check_circle, color: Colors.white),
                  const SizedBox(width: 12),
                  Text('Đã tải xuống báo cáo ${_selectedFormat.toUpperCase()}'),
                ],
              ),
              backgroundColor: Colors.green,
            ),
          );
        }
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).clearSnackBars();
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Row(
              children: [
                const Icon(Icons.error, color: Colors.white),
                const SizedBox(width: 12),
                Text('Lỗi: ${e.toString()}'),
              ],
            ),
            backgroundColor: Colors.red,
          ),
        );
      }
    } finally {
      if (mounted) {
        setState(() => _isExporting = false);
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return SingleChildScrollView(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // Header
          Row(
            children: [
              IconButton(
                icon: const Icon(Icons.arrow_back),
                onPressed: () => context.go('/contracts/${widget.contractId}'),
              ),
              const SizedBox(width: 8),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      'Xuất báo cáo',
                      style: Theme.of(context).textTheme.displaySmall,
                    ),
                    const SizedBox(height: 4),
                    Text(
                      'Tùy chỉnh và xuất báo cáo phân tích',
                      style: Theme.of(context).textTheme.bodyMedium,
                    ),
                  ],
                ),
              ),
            ],
          ),
          
          const SizedBox(height: 24),
          
          Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              // Settings
              Expanded(
                flex: 2,
                child: Card(
                  child: Padding(
                    padding: const EdgeInsets.all(24),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          'Cài đặt báo cáo',
                          style: Theme.of(context).textTheme.titleLarge,
                        ),
                        const SizedBox(height: 24),
                        
                        // Format Selection
                        Text(
                          'Định dạng',
                          style: Theme.of(context).textTheme.bodyLarge?.copyWith(
                                fontWeight: FontWeight.w600,
                              ),
                        ),
                        const SizedBox(height: 12),
                        Row(
                          children: [
                            Expanded(
                              child: RadioListTile<String>(
                                title: const Text('PDF'),
                                value: 'pdf',
                                groupValue: _selectedFormat,
                                onChanged: (value) {
                                  setState(() => _selectedFormat = value!);
                                },
                              ),
                            ),
                            Expanded(
                              child: RadioListTile<String>(
                                title: const Text('DOCX'),
                                value: 'excel',
                                groupValue: _selectedFormat,
                                onChanged: (value) {
                                  setState(() => _selectedFormat = value!);
                                },
                              ),
                            ),
                          ],
                        ),
                        
                        const SizedBox(height: 24),
                        const Divider(),
                        const SizedBox(height: 24),
                        
                        // Content Options
                        Text(
                          'Nội dung',
                          style: Theme.of(context).textTheme.bodyLarge?.copyWith(
                                fontWeight: FontWeight.w600,
                              ),
                        ),
                        const SizedBox(height: 12),
                        CheckboxListTile(
                          title: const Text('Tóm tắt tổng quan'),
                          value: _includeSummary,
                          onChanged: (value) {
                            setState(() => _includeSummary = value!);
                          },
                        ),
                        CheckboxListTile(
                          title: const Text('Chi tiết điều khoản'),
                          value: _includeDetails,
                          onChanged: (value) {
                            setState(() => _includeDetails = value!);
                          },
                        ),
                        CheckboxListTile(
                          title: const Text('Biểu đồ phân tích'),
                          value: _includeCharts,
                          onChanged: (value) {
                            setState(() => _includeCharts = value!);
                          },
                        ),
                        
                        const SizedBox(height: 24),
                        
                        // Export Button
                        SizedBox(
                          width: double.infinity,
                          child: ElevatedButton.icon(
                            onPressed: _isExporting ? null : _exportReport,
                            icon: _isExporting 
                                ? const SizedBox(
                                    width: 20,
                                    height: 20,
                                    child: CircularProgressIndicator(strokeWidth: 2),
                                  )
                                : const Icon(Icons.download),
                            label: Text(_isExporting ? 'Đang xuất...' : 'Xuất báo cáo'),
                          ),
                        ),
                      ],
                    ),
                  ),
                ),
              ),
              
              const SizedBox(width: 16),
              
              // Preview
              Expanded(
                flex: 3,
                child: Card(
                  child: Padding(
                    padding: const EdgeInsets.all(24),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          'Xem trước',
                          style: Theme.of(context).textTheme.titleLarge,
                        ),
                        const SizedBox(height: 16),
                        Container(
                          height: 600,
                          decoration: BoxDecoration(
                            color: AppTheme.backgroundColor,
                            borderRadius: BorderRadius.circular(8),
                            border: Border.all(color: AppTheme.borderColor),
                          ),
                          child: Center(
                            child: Column(
                              mainAxisAlignment: MainAxisAlignment.center,
                              children: [
                                Icon(
                                  Icons.description_outlined,
                                  size: 64,
                                  color: AppTheme.textTertiary,
                                ),
                                const SizedBox(height: 16),
                                Text(
                                  'Xem trước báo cáo',
                                  style: Theme.of(context).textTheme.bodyLarge,
                                ),
                              ],
                            ),
                          ),
                        ),
                      ],
                    ),
                  ),
                ),
              ),
            ],
          ),
        ],
      ),
    );
  }
}
