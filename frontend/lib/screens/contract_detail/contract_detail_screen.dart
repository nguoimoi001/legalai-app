import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:intl/intl.dart';
import '../../core/theme/app_theme.dart';
import '../../services/api_service.dart';
import '../../widgets/common/risk_badge.dart';

class ContractDetailScreen extends StatefulWidget {
  final String contractId;

  const ContractDetailScreen({super.key, required this.contractId});

  @override
  State<ContractDetailScreen> createState() => _ContractDetailScreenState();
}

class _ContractDetailScreenState extends State<ContractDetailScreen> {
  Map<String, dynamic>? _contract;
  List<dynamic> _clauses = [];
  bool _isLoading = true;
  String? _error;

  @override
  void initState() {
    super.initState();
    _loadContractDetails();
  }

  Future<void> _loadContractDetails() async {
    setState(() {
      _isLoading = true;
      _error = null;
    });

    try {
      final contract = await apiService.getContract(widget.contractId);
      final clauses = await apiService.getContractClauses(widget.contractId);
      
      setState(() {
        _contract = contract;
        _clauses = clauses;
        _isLoading = false;
      });
    } catch (e) {
      setState(() {
        _error = e.toString();
        _isLoading = false;
      });
    }
  }

  String _formatDate(String? dateStr) {
    if (dateStr == null) return '';
    try {
      final date = DateTime.parse(dateStr);
      return DateFormat('dd/MM/yyyy HH:mm').format(date);
    } catch (e) {
      return dateStr;
    }
  }

  @override
  Widget build(BuildContext context) {
    if (_isLoading) {
      return const Center(child: CircularProgressIndicator());
    }

    if (_error != null) {
      return Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            const Icon(Icons.error_outline, size: 64, color: Colors.red),
            const SizedBox(height: 16),
            Text('Lỗi: $_error'),
            const SizedBox(height: 16),
            ElevatedButton(
              onPressed: _loadContractDetails,
              child: const Text('Thử lại'),
            ),
            const SizedBox(height: 8),
            TextButton(
              onPressed: () => context.go('/'),
              child: const Text('Về trang chủ'),
            ),
          ],
        ),
      );
    }

    if (_contract == null) {
      return const Center(child: Text('Không tìm thấy hợp đồng'));
    }

    final totalClauses = _contract!['total_clauses'] ?? _clauses.length;
    final highCount = _contract!['risk_high_count'] ?? 0;
    final mediumCount = _contract!['risk_medium_count'] ?? 0;
    final lowCount = _contract!['risk_low_count'] ?? 0;

    return SingleChildScrollView(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // Header
          Row(
            children: [
              IconButton(
                icon: const Icon(Icons.arrow_back),
                onPressed: () => context.go('/history'),
              ),
              const SizedBox(width: 8),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      _contract!['file_name'] ?? 'Hợp đồng',
                      style: Theme.of(context).textTheme.displaySmall,
                    ),
                    const SizedBox(height: 4),
                    Text(
                      'Tải lên: ${_formatDate(_contract!['uploaded_at'])} • $totalClauses điều khoản',
                      style: Theme.of(context).textTheme.bodyMedium,
                    ),
                  ],
                ),
              ),
              _buildStatusBadge(_contract!['status']),
              const SizedBox(width: 16),
              ElevatedButton.icon(
                onPressed: () => context.go('/report/${widget.contractId}'),
                icon: const Icon(Icons.download),
                label: const Text('Xuất báo cáo'),
              ),
            ],
          ),
          
          const SizedBox(height: 24),
          
          // Risk Summary
          Card(
            child: Padding(
              padding: const EdgeInsets.all(24),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      Text(
                        'Tổng quan rủi ro',
                        style: Theme.of(context).textTheme.titleLarge,
                      ),
                      if (_contract!['overall_risk_score'] != null)
                        Container(
                          padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
                          decoration: BoxDecoration(
                            color: _getRiskColor(_contract!['overall_risk_score']).withOpacity(0.1),
                            borderRadius: BorderRadius.circular(20),
                          ),
                          child: Text(
                            'Điểm rủi ro: ${(_contract!['overall_risk_score'] * 100).toStringAsFixed(0)}%',
                            style: TextStyle(
                              color: _getRiskColor(_contract!['overall_risk_score']),
                              fontWeight: FontWeight.bold,
                            ),
                          ),
                        ),
                    ],
                  ),
                  const SizedBox(height: 16),
                  Row(
                    children: [
                      Expanded(
                        child: _buildRiskStat(context, 'An toàn', lowCount.toString(), AppTheme.riskLow),
                      ),
                      const SizedBox(width: 16),
                      Expanded(
                        child: _buildRiskStat(context, 'Trung bình', mediumCount.toString(), AppTheme.riskMedium),
                      ),
                      const SizedBox(width: 16),
                      Expanded(
                        child: _buildRiskStat(context, 'Rủi ro cao', highCount.toString(), AppTheme.riskHigh),
                      ),
                    ],
                  ),
                ],
              ),
            ),
          ),
          
          const SizedBox(height: 24),
          
          // Clauses List
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Text(
                'Danh sách điều khoản (${_clauses.length})',
                style: Theme.of(context).textTheme.titleLarge,
              ),
              IconButton(
                icon: const Icon(Icons.refresh),
                onPressed: _loadContractDetails,
                tooltip: 'Làm mới',
              ),
            ],
          ),
          const SizedBox(height: 16),
          
          if (_clauses.isEmpty)
            Card(
              child: Padding(
                padding: const EdgeInsets.all(32),
                child: Center(
                  child: Text(
                    'Chưa có điều khoản nào được phân tích',
                    style: Theme.of(context).textTheme.bodyMedium,
                  ),
                ),
              ),
            )
          else
            ..._clauses.map((clause) => _buildClauseCard(context, clause)).toList(),
        ],
      ),
    );
  }

  Widget _buildStatusBadge(String? status) {
    Color color;
    String label;
    IconData icon;
    
    switch (status) {
      case 'completed':
        color = AppTheme.riskLow;
        label = 'Hoàn thành';
        icon = Icons.check_circle;
        break;
      case 'processing':
        color = AppTheme.riskMedium;
        label = 'Đang xử lý';
        icon = Icons.hourglass_empty;
        break;
      case 'failed':
        color = AppTheme.riskHigh;
        label = 'Lỗi';
        icon = Icons.error;
        break;
      default:
        color = Colors.grey;
        label = 'Chờ xử lý';
        icon = Icons.schedule;
    }
    
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
      decoration: BoxDecoration(
        color: color.withOpacity(0.1),
        borderRadius: BorderRadius.circular(20),
        border: Border.all(color: color.withOpacity(0.5)),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(icon, size: 16, color: color),
          const SizedBox(width: 4),
          Text(label, style: TextStyle(color: color, fontWeight: FontWeight.w600)),
        ],
      ),
    );
  }

  Color _getRiskColor(double score) {
    if (score >= 0.7) return AppTheme.riskHigh;
    if (score >= 0.4) return AppTheme.riskMedium;
    return AppTheme.riskLow;
  }

  Widget _buildRiskStat(BuildContext context, String label, String value, Color color) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: color.withOpacity(0.1),
        borderRadius: BorderRadius.circular(8),
      ),
      child: Column(
        children: [
          Text(
            value,
            style: Theme.of(context).textTheme.displayMedium?.copyWith(
                  color: color,
                  fontWeight: FontWeight.bold,
                ),
          ),
          const SizedBox(height: 4),
          Text(
            label,
            style: Theme.of(context).textTheme.bodyMedium,
          ),
        ],
      ),
    );
  }

  Widget _buildClauseCard(BuildContext context, Map<String, dynamic> clause) {
    final riskLevel = clause['risk_level'] ?? 'low';
    final clauseNumber = clause['clause_number'] ?? '';
    final content = clause['clause_content'] ?? '';
    final explanation = clause['explanation'] ?? '';
    final recommendations = clause['recommendations'] ?? '';
    final legalRefs = clause['legal_references'] as List<dynamic>? ?? [];
    final riskScore = clause['risk_score'];
    
    return Card(
      margin: const EdgeInsets.only(bottom: 12),
      child: ExpansionTile(
        leading: RiskBadge(riskLevel: riskLevel, showIcon: true),
        title: Text(
          'Điều $clauseNumber: ${_truncateText(content, 50)}',
          style: Theme.of(context).textTheme.bodyLarge?.copyWith(
                fontWeight: FontWeight.w600,
              ),
        ),
        subtitle: riskScore != null
            ? Text(
                'Điểm rủi ro: ${(riskScore * 100).toStringAsFixed(0)}%',
                style: TextStyle(
                  color: _getRiskColor(riskScore),
                  fontSize: 12,
                ),
              )
            : null,
        children: [
          Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                // Content
                Text(
                  'Nội dung điều khoản:',
                  style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                        fontWeight: FontWeight.w600,
                      ),
                ),
                const SizedBox(height: 8),
                Container(
                  width: double.infinity,
                  padding: const EdgeInsets.all(12),
                  decoration: BoxDecoration(
                    color: Colors.grey.shade100,
                    borderRadius: BorderRadius.circular(8),
                  ),
                  child: Text(content, style: Theme.of(context).textTheme.bodyMedium),
                ),
                
                if (explanation.isNotEmpty) ...[
                  const SizedBox(height: 16),
                  Text(
                    'Phân tích rủi ro:',
                    style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                          fontWeight: FontWeight.w600,
                        ),
                  ),
                  const SizedBox(height: 8),
                  Text(explanation, style: Theme.of(context).textTheme.bodyMedium),
                ],
                
                if (recommendations.isNotEmpty) ...[
                  const SizedBox(height: 16),
                  Text(
                    'Khuyến nghị:',
                    style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                          fontWeight: FontWeight.w600,
                          color: AppTheme.primaryColor,
                        ),
                  ),
                  const SizedBox(height: 8),
                  Container(
                    width: double.infinity,
                    padding: const EdgeInsets.all(12),
                    decoration: BoxDecoration(
                      color: AppTheme.primaryColor.withOpacity(0.1),
                      borderRadius: BorderRadius.circular(8),
                      border: Border.all(color: AppTheme.primaryColor.withOpacity(0.3)),
                    ),
                    child: Text(recommendations, style: Theme.of(context).textTheme.bodyMedium),
                  ),
                ],
                
                if (legalRefs.isNotEmpty) ...[
                  const SizedBox(height: 16),
                  Text(
                    'Căn cứ pháp luật:',
                    style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                          fontWeight: FontWeight.w600,
                        ),
                  ),
                  const SizedBox(height: 8),
                  Wrap(
                    spacing: 8,
                    runSpacing: 8,
                    children: legalRefs.map((ref) => Chip(
                      avatar: const Icon(Icons.gavel, size: 16),
                      label: Text(ref.toString()),
                      backgroundColor: Colors.blue.shade50,
                    )).toList(),
                  ),
                ],
              ],
            ),
          ),
        ],
      ),
    );
  }

  String _truncateText(String text, int maxLength) {
    if (text.length <= maxLength) return text;
    return '${text.substring(0, maxLength)}...';
  }
}
