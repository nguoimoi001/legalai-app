import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:file_picker/file_picker.dart';
import 'package:go_router/go_router.dart';
import 'dart:typed_data';
import '../../core/theme/app_theme.dart';
import '../../providers/analysis_provider.dart';
import '../../providers/progress_provider.dart';

class UploadScreen extends ConsumerStatefulWidget {
  const UploadScreen({super.key});

  @override
  ConsumerState<UploadScreen> createState() => _UploadScreenState();
}

class _UploadScreenState extends ConsumerState<UploadScreen> {
  bool _isDragging = false;
  String? _selectedFileName;
  int? _selectedFileSize;
  Uint8List? _selectedFileBytes;

  @override
  Widget build(BuildContext context) {
    final analysisState = ref.watch(analysisProvider);
    
    return SingleChildScrollView(
      child: Center(
        child: Container(
          constraints: const BoxConstraints(maxWidth: 800),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              // Header
              Text(
                'Tải lên hợp đồng',
                style: Theme.of(context).textTheme.displaySmall,
              ),
              const SizedBox(height: 4),
              Text(
                'Tải lên hợp đồng lao động để phân tích rủi ro pháp lý',
                style: Theme.of(context).textTheme.bodyMedium,
              ),
              
              const SizedBox(height: 32),
              
              // Hiển thị trạng thái phân tích đang chạy
              if (analysisState.isActive) ...[
                _buildActiveAnalysisCard(context, analysisState),
                const SizedBox(height: 24),
              ],
              
              // Upload Area
              Card(
                child: Padding(
                  padding: const EdgeInsets.all(32),
                  child: Column(
                    children: [
                      // Drag & Drop Area
                      MouseRegion(
                        onEnter: (_) => setState(() => _isDragging = true),
                        onExit: (_) => setState(() => _isDragging = false),
                        child: GestureDetector(
                          onTap: analysisState.isActive ? null : _pickFile,
                          child: Container(
                            height: 300,
                            decoration: BoxDecoration(
                              color: _isDragging
                                  ? AppTheme.primaryColor.withOpacity(0.05)
                                  : analysisState.isActive 
                                      ? AppTheme.backgroundColor.withOpacity(0.5)
                                      : AppTheme.backgroundColor,
                              border: Border.all(
                                color: _isDragging
                                    ? AppTheme.primaryColor
                                    : AppTheme.borderColor,
                                width: 2,
                                strokeAlign: BorderSide.strokeAlignInside,
                              ),
                              borderRadius: BorderRadius.circular(12),
                            ),
                            child: Column(
                              mainAxisAlignment: MainAxisAlignment.center,
                              children: [
                                Icon(
                                  _isDragging
                                      ? Icons.cloud_upload
                                      : Icons.upload_file_outlined,
                                  size: 64,
                                  color: _isDragging
                                      ? AppTheme.primaryColor
                                      : analysisState.isActive
                                          ? AppTheme.textSecondary.withOpacity(0.5)
                                          : AppTheme.textSecondary,
                                ),
                                const SizedBox(height: 16),
                                Text(
                                  _isDragging
                                      ? 'Thả file vào đây'
                                      : analysisState.isActive
                                          ? 'Đang phân tích hợp đồng khác...'
                                          : 'Kéo thả file vào đây',
                                  style: Theme.of(context).textTheme.titleLarge?.copyWith(
                                        color: _isDragging
                                            ? AppTheme.primaryColor
                                            : analysisState.isActive
                                                ? AppTheme.textSecondary.withOpacity(0.5)
                                                : AppTheme.textPrimary,
                                      ),
                                ),
                                const SizedBox(height: 8),
                                Text(
                                  'hoặc',
                                  style: Theme.of(context).textTheme.bodyMedium,
                                ),
                                const SizedBox(height: 16),
                                ElevatedButton.icon(
                                  onPressed: analysisState.isActive ? null : _pickFile,
                                  icon: const Icon(Icons.folder_open),
                                  label: const Text('Chọn file từ máy tính'),
                                ),
                                const SizedBox(height: 24),
                                Text(
                                  'Hỗ trợ: PDF, DOCX, TXT (Tối đa 10MB)',
                                  style: Theme.of(context).textTheme.bodySmall,
                                ),
                              ],
                            ),
                          ),
                        ),
                      ),
                      
                      // Selected File Info
                      if (_selectedFileName != null && !analysisState.isActive) ...[
                        const SizedBox(height: 24),
                        Container(
                          padding: const EdgeInsets.all(16),
                          decoration: BoxDecoration(
                            color: AppTheme.primaryColor.withOpacity(0.05),
                            borderRadius: BorderRadius.circular(8),
                            border: Border.all(
                              color: AppTheme.primaryColor.withOpacity(0.2),
                            ),
                          ),
                          child: Row(
                            children: [
                              Icon(
                                Icons.description,
                                color: AppTheme.primaryColor,
                                size: 32,
                              ),
                              const SizedBox(width: 16),
                              Expanded(
                                child: Column(
                                  crossAxisAlignment: CrossAxisAlignment.start,
                                  children: [
                                    Text(
                                      _selectedFileName!,
                                      style: Theme.of(context).textTheme.bodyLarge?.copyWith(
                                            fontWeight: FontWeight.w600,
                                          ),
                                    ),
                                    const SizedBox(height: 4),
                                    Text(
                                      _formatFileSize(_selectedFileSize ?? 0),
                                      style: Theme.of(context).textTheme.bodySmall,
                                    ),
                                  ],
                                ),
                              ),
                              IconButton(
                                onPressed: () {
                                  setState(() {
                                    _selectedFileName = null;
                                    _selectedFileSize = null;
                                    _selectedFileBytes = null;
                                  });
                                },
                                icon: const Icon(Icons.close),
                                color: AppTheme.textSecondary,
                              ),
                            ],
                          ),
                        ),
                      ],
                      
                      // Action Buttons
                      if (_selectedFileName != null && !analysisState.isActive) ...[
                        const SizedBox(height: 24),
                        Row(
                          children: [
                            Expanded(
                              child: OutlinedButton(
                                onPressed: () {
                                  setState(() {
                                    _selectedFileName = null;
                                    _selectedFileSize = null;
                                    _selectedFileBytes = null;
                                  });
                                },
                                child: const Text('Hủy'),
                              ),
                            ),
                            const SizedBox(width: 16),
                            Expanded(
                              child: ElevatedButton.icon(
                                onPressed: _uploadFile,
                                icon: const Icon(Icons.cloud_upload),
                                label: const Text('Tải lên & Phân tích'),
                              ),
                            ),
                          ],
                        ),
                      ],
                    ],
                  ),
                ),
              ),
              
              const SizedBox(height: 32),
              
              // Analysis Result - hiển thị kết quả từ provider
              if (analysisState.hasResult) ...[
                _buildAnalysisResultCard(context, analysisState),
                const SizedBox(height: 32),
              ],
              
              // Instructions
              Card(
                child: Padding(
                  padding: const EdgeInsets.all(24),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(
                        children: [
                          Icon(
                            Icons.info_outline,
                            color: AppTheme.primaryColor,
                          ),
                          const SizedBox(width: 12),
                          Text(
                            'Hướng dẫn',
                            style: Theme.of(context).textTheme.titleLarge,
                          ),
                        ],
                      ),
                      const SizedBox(height: 16),
                      _buildInstructionItem(
                        context,
                        '1',
                        'Chuẩn bị file',
                        'Đảm bảo file hợp đồng ở định dạng PDF, DOCX hoặc TXT',
                      ),
                      const SizedBox(height: 12),
                      _buildInstructionItem(
                        context,
                        '2',
                        'Tải lên',
                        'Kéo thả hoặc chọn file từ máy tính của bạn',
                      ),
                      const SizedBox(height: 12),
                      _buildInstructionItem(
                        context,
                        '3',
                        'Phân tích',
                        'Hệ thống AI sẽ tự động phân tích và cảnh báo rủi ro pháp lý',
                      ),
                      const SizedBox(height: 12),
                      _buildInstructionItem(
                        context,
                        '4',
                        'Xem kết quả',
                        'Xem chi tiết phân tích, điều khoản rủi ro và căn cứ pháp luật',
                      ),
                    ],
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  /// Card hiển thị phân tích đang chạy
  Widget _buildActiveAnalysisCard(BuildContext context, AnalysisState state) {
    return Card(
      child: Container(
        padding: const EdgeInsets.all(20),
        decoration: BoxDecoration(
          borderRadius: BorderRadius.circular(12),
          border: Border.all(
            color: Colors.orange.withOpacity(0.3),
            width: 2,
          ),
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Container(
                  padding: const EdgeInsets.all(8),
                  decoration: BoxDecoration(
                    color: Colors.orange.withOpacity(0.1),
                    borderRadius: BorderRadius.circular(8),
                  ),
                  child: const SizedBox(
                    width: 24,
                    height: 24,
                    child: CircularProgressIndicator(
                      strokeWidth: 2,
                      valueColor: AlwaysStoppedAnimation<Color>(Colors.orange),
                    ),
                  ),
                ),
                const SizedBox(width: 16),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        state.status == AnalysisStatus.uploading
                            ? 'Đang tải lên...'
                            : 'Đang phân tích với AI...',
                        style: Theme.of(context).textTheme.titleMedium?.copyWith(
                              fontWeight: FontWeight.bold,
                            ),
                      ),
                      const SizedBox(height: 4),
                      Text(
                        state.fileName ?? '',
                        style: Theme.of(context).textTheme.bodySmall,
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                      ),
                    ],
                  ),
                ),
                Text(
                  '${(state.progress * 100).toInt()}%',
                  style: Theme.of(context).textTheme.titleLarge?.copyWith(
                        color: Colors.orange,
                        fontWeight: FontWeight.bold,
                      ),
                ),
              ],
            ),
            const SizedBox(height: 16),
            ClipRRect(
              borderRadius: BorderRadius.circular(4),
              child: LinearProgressIndicator(
                value: state.progress,
                backgroundColor: AppTheme.borderColor,
                valueColor: const AlwaysStoppedAnimation<Color>(Colors.orange),
                minHeight: 8,
              ),
            ),
            const SizedBox(height: 12),
            Text(
              'Ollama AI đang phân tích từng điều khoản theo pháp luật Việt Nam. '
              'Bạn có thể chuyển sang trang khác, tiến trình sẽ tiếp tục chạy ngầm.',
              style: Theme.of(context).textTheme.bodySmall?.copyWith(
                    fontStyle: FontStyle.italic,
                  ),
            ),
          ],
        ),
      ),
    );
  }

  /// Card hiển thị kết quả phân tích
  Widget _buildAnalysisResultCard(BuildContext context, AnalysisState state) {
    final result = state.result!;
    
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Icon(
                  Icons.check_circle,
                  color: AppTheme.riskLow,
                  size: 32,
                ),
                const SizedBox(width: 12),
                Text(
                  'Kết quả phân tích',
                  style: Theme.of(context).textTheme.titleLarge,
                ),
                const Spacer(),
                TextButton.icon(
                  onPressed: () {
                    ref.read(analysisProvider.notifier).dismiss();
                  },
                  icon: const Icon(Icons.close, size: 18),
                  label: const Text('Đóng'),
                ),
              ],
            ),
            const SizedBox(height: 24),
            
            // Summary Stats
            Row(
              children: [
                Expanded(
                  child: _buildResultStat(
                    context,
                    'Tổng điều khoản',
                    result['total_clauses'].toString(),
                    Icons.article_outlined,
                    AppTheme.primaryColor,
                  ),
                ),
                const SizedBox(width: 16),
                Expanded(
                  child: _buildResultStat(
                    context,
                    'Rủi ro cao',
                    result['risk_summary']['high'].toString(),
                    Icons.warning,
                    AppTheme.riskHigh,
                  ),
                ),
                const SizedBox(width: 16),
                Expanded(
                  child: _buildResultStat(
                    context,
                    'Rủi ro trung bình',
                    result['risk_summary']['medium'].toString(),
                    Icons.info,
                    AppTheme.riskMedium,
                  ),
                ),
                const SizedBox(width: 16),
                Expanded(
                  child: _buildResultStat(
                    context,
                    'An toàn',
                    result['risk_summary']['low'].toString(),
                    Icons.check_circle,
                    AppTheme.riskLow,
                  ),
                ),
              ],
            ),
            
            const SizedBox(height: 24),
            
            // Action Buttons
            Row(
              children: [
                Expanded(
                  child: OutlinedButton.icon(
                    onPressed: () {
                      ref.read(analysisProvider.notifier).dismiss();
                      setState(() {
                        _selectedFileName = null;
                        _selectedFileSize = null;
                        _selectedFileBytes = null;
                      });
                    },
                    icon: const Icon(Icons.upload_file),
                    label: const Text('Tải lên hợp đồng khác'),
                  ),
                ),
                const SizedBox(width: 16),
                Expanded(
                  child: ElevatedButton.icon(
                    onPressed: () {
                      if (state.contractId != null) {
                        context.go('/contracts/${state.contractId}');
                      }
                    },
                    icon: const Icon(Icons.visibility),
                    label: const Text('Xem chi tiết phân tích'),
                  ),
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildInstructionItem(
    BuildContext context,
    String number,
    String title,
    String description,
  ) {
    return Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Container(
          width: 32,
          height: 32,
          decoration: BoxDecoration(
            color: AppTheme.primaryColor,
            borderRadius: BorderRadius.circular(16),
          ),
          child: Center(
            child: Text(
              number,
              style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                    color: Colors.white,
                    fontWeight: FontWeight.bold,
                  ),
            ),
          ),
        ),
        const SizedBox(width: 12),
        Expanded(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                title,
                style: Theme.of(context).textTheme.bodyLarge?.copyWith(
                      fontWeight: FontWeight.w600,
                    ),
              ),
              const SizedBox(height: 4),
              Text(
                description,
                style: Theme.of(context).textTheme.bodyMedium,
              ),
            ],
          ),
        ),
      ],
    );
  }

  Future<void> _pickFile() async {
    final result = await FilePicker.platform.pickFiles(
      type: FileType.custom,
      allowedExtensions: ['pdf', 'docx', 'txt'],
      withData: true,
    );

    if (result != null && result.files.isNotEmpty) {
      final file = result.files.first;
      
      // Check file size (max 10MB)
      if (file.size > 10 * 1024 * 1024) {
        if (mounted) {
          ScaffoldMessenger.of(context).showSnackBar(
            const SnackBar(
              content: Text('File quá lớn. Vui lòng chọn file nhỏ hơn 10MB'),
              backgroundColor: AppTheme.riskHigh,
            ),
          );
        }
        return;
      }

      setState(() {
        _selectedFileName = file.name;
        _selectedFileSize = file.size;
        _selectedFileBytes = file.bytes;
      });
    }
  }

  Future<void> _uploadFile() async {
    if (_selectedFileBytes == null || _selectedFileName == null) return;
    
    // Lưu reference trước khi clear
    final bytes = _selectedFileBytes!;
    final name = _selectedFileName!;
    
    // Clear local state ngay lập tức
    setState(() {
      _selectedFileName = null;
      _selectedFileSize = null;
      _selectedFileBytes = null;
    });
    
    // Sử dụng analysis provider để phân tích - KHÔNG await
    // Điều này cho phép UI responsive ngay lập tức
    final contractId = await ref.read(analysisProvider.notifier).startAnalysis(bytes, name);
    
    // Start tracking progress
    if (contractId != null) {
      ref.read(progressProvider.notifier).startTracking(contractId, name);
    }
    
    // Hiển thị thông báo đã bắt đầu
    if (mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text('Đã bắt đầu phân tích! Bạn có thể chuyển trang, tiến trình sẽ tiếp tục.'),
          backgroundColor: Colors.blue,
          duration: Duration(seconds: 3),
        ),
      );
    }
  }

  Widget _buildResultStat(
    BuildContext context,
    String label,
    String value,
    IconData icon,
    Color color,
  ) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: color.withOpacity(0.1),
        borderRadius: BorderRadius.circular(8),
        border: Border.all(color: color.withOpacity(0.3)),
      ),
      child: Column(
        children: [
          Icon(icon, color: color, size: 32),
          const SizedBox(height: 8),
          Text(
            value,
            style: Theme.of(context).textTheme.headlineMedium?.copyWith(
                  color: color,
                  fontWeight: FontWeight.bold,
                ),
          ),
          const SizedBox(height: 4),
          Text(
            label,
            style: Theme.of(context).textTheme.bodySmall,
            textAlign: TextAlign.center,
          ),
        ],
      ),
    );
  }

  String _formatFileSize(int bytes) {
    if (bytes < 1024) {
      return '$bytes B';
    } else if (bytes < 1024 * 1024) {
      return '${(bytes / 1024).toStringAsFixed(1)} KB';
    } else {
      return '${(bytes / (1024 * 1024)).toStringAsFixed(1)} MB';
    }
  }
}
