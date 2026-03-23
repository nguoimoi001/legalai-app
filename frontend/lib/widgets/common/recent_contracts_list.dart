import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:intl/intl.dart';
import '../../core/theme/app_theme.dart';
import 'risk_badge.dart';

class RecentContractsList extends StatelessWidget {
  final List<dynamic>? contracts;
  final bool isScrollable;
  final ScrollController? scrollController;
  final Function(String contractId, String fileName)? onDeleteContract;
  final bool isLoadingMore;
  final bool hasMore;

  const RecentContractsList({
    super.key,
    this.contracts,
    this.isScrollable = false,
    this.scrollController,
    this.onDeleteContract,
    this.isLoadingMore = false,
    this.hasMore = false,
  });

  String _getRiskLevel(Map<String, dynamic> contract) {
    final high = contract['risk_high_count'] ?? 0;
    final medium = contract['risk_medium_count'] ?? 0;

    if (high > 0) return 'high';
    if (medium > 0) return 'medium';
    return 'low';
  }

  String _formatDate(String dateStr) {
    try {
      final date = DateTime.parse(dateStr);
      return DateFormat('dd/MM/yyyy HH:mm').format(date);
    } catch (e) {
      return dateStr;
    }
  }

  String _getStatusLabel(String? status) {
    switch (status) {
      case 'completed':
        return 'Hoàn thành';
      case 'processing':
        return 'Đang xử lý';
      case 'failed':
        return 'Thất bại';
      default:
        return 'Chờ xử lý';
    }
  }

  Color _getStatusColor(String? status) {
    switch (status) {
      case 'completed':
        return Colors.green;
      case 'processing':
        return Colors.orange;
      case 'failed':
        return Colors.red;
      default:
        return Colors.grey;
    }
  }

  void _showDeleteDialog(BuildContext context, Map<String, dynamic> contract) {
    showDialog(
      context: context,
      builder: (ctx) => AlertDialog(
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
        title: Row(
          children: [
            Icon(Icons.warning_amber_rounded, color: Colors.red[700], size: 28),
            const SizedBox(width: 10),
            const Text('Xác nhận xóa'),
          ],
        ),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text('Bạn có chắc chắn muốn xóa hợp đồng:'),
            const SizedBox(height: 8),
            Container(
              padding: const EdgeInsets.all(12),
              decoration: BoxDecoration(
                color: Colors.red.withOpacity(0.05),
                borderRadius: BorderRadius.circular(8),
                border: Border.all(color: Colors.red.withOpacity(0.2)),
              ),
              child: Row(
                children: [
                  Icon(Icons.description, color: Colors.red[400], size: 20),
                  const SizedBox(width: 8),
                  Expanded(
                    child: Text(
                      contract['file_name'] ?? 'Hợp đồng',
                      style: const TextStyle(fontWeight: FontWeight.w600),
                      maxLines: 2,
                      overflow: TextOverflow.ellipsis,
                    ),
                  ),
                ],
              ),
            ),
            const SizedBox(height: 12),
            Text(
              'Toàn bộ kết quả phân tích sẽ bị xóa vĩnh viễn.\nHành động này không thể hoàn tác.',
              style: TextStyle(color: Colors.grey[600], fontSize: 13),
            ),
          ],
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(ctx),
            child: const Text('Hủy'),
          ),
          ElevatedButton.icon(
            onPressed: () {
              Navigator.pop(ctx);
              onDeleteContract?.call(
                contract['id'] as String,
                contract['file_name'] as String,
              );
            },
            icon: const Icon(Icons.delete_forever, size: 18),
            label: const Text('Xóa'),
            style: ElevatedButton.styleFrom(
              backgroundColor: Colors.red[700],
              foregroundColor: Colors.white,
            ),
          ),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    if (contracts == null || contracts!.isEmpty) {
      return Center(
        child: Padding(
          padding: const EdgeInsets.all(32),
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              Icon(Icons.inbox_outlined, size: 56, color: AppTheme.textTertiary),
              const SizedBox(height: 16),
              Text(
                'Chưa có hợp đồng nào',
                style: Theme.of(context).textTheme.bodyMedium,
              ),
            ],
          ),
        ),
      );
    }

    final itemCount = contracts!.length + (isLoadingMore || hasMore ? 1 : 0);

    return ListView.separated(
      controller: scrollController,
      shrinkWrap: !isScrollable,
      physics: isScrollable
          ? const AlwaysScrollableScrollPhysics()
          : const NeverScrollableScrollPhysics(),
      itemCount: itemCount,
      separatorBuilder: (context, index) => const Divider(height: 1),
      itemBuilder: (context, index) {
        // Footer: loading indicator
        if (index >= contracts!.length) {
          return Padding(
            padding: const EdgeInsets.symmetric(vertical: 16),
            child: Center(
              child: isLoadingMore
                  ? const SizedBox(
                      width: 24,
                      height: 24,
                      child: CircularProgressIndicator(strokeWidth: 2),
                    )
                  : Text(
                      'Cuộn xuống để tải thêm...',
                      style: TextStyle(
                        color: AppTheme.textTertiary,
                        fontSize: 13,
                      ),
                    ),
            ),
          );
        }

        final contract = contracts![index] as Map<String, dynamic>;
        final totalClauses = (contract['risk_high_count'] ?? 0) +
            (contract['risk_medium_count'] ?? 0) +
            (contract['risk_low_count'] ?? 0);
        final status = contract['status'] as String?;

        return ListTile(
          contentPadding:
              const EdgeInsets.symmetric(vertical: 8, horizontal: 4),
          leading: Container(
            width: 48,
            height: 48,
            decoration: BoxDecoration(
              color: AppTheme.primaryColor.withOpacity(0.1),
              borderRadius: BorderRadius.circular(8),
            ),
            child: Icon(
              Icons.description,
              color: AppTheme.primaryColor,
            ),
          ),
          title: Text(
            contract['file_name'] ?? 'Hợp đồng',
            style: Theme.of(context).textTheme.bodyLarge?.copyWith(
                  fontWeight: FontWeight.w600,
                ),
            maxLines: 1,
            overflow: TextOverflow.ellipsis,
          ),
          subtitle: Padding(
            padding: const EdgeInsets.only(top: 4),
            child: Wrap(
              spacing: 12,
              runSpacing: 4,
              children: [
                Row(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Icon(Icons.calendar_today,
                        size: 14, color: AppTheme.textTertiary),
                    const SizedBox(width: 4),
                    Text(
                      _formatDate(contract['uploaded_at'] ?? ''),
                      style: Theme.of(context).textTheme.bodySmall,
                    ),
                  ],
                ),
                Row(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Icon(Icons.article_outlined,
                        size: 14, color: AppTheme.textTertiary),
                    const SizedBox(width: 4),
                    Text(
                      '$totalClauses điều khoản',
                      style: Theme.of(context).textTheme.bodySmall,
                    ),
                  ],
                ),
                Row(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Icon(Icons.circle,
                        size: 8, color: _getStatusColor(status)),
                    const SizedBox(width: 4),
                    Text(
                      _getStatusLabel(status),
                      style: Theme.of(context).textTheme.bodySmall?.copyWith(
                            color: _getStatusColor(status),
                          ),
                    ),
                  ],
                ),
              ],
            ),
          ),
          trailing: Row(
            mainAxisSize: MainAxisSize.min,
            children: [
              if (status == 'completed')
                RiskBadge(riskLevel: _getRiskLevel(contract)),
              const SizedBox(width: 8),
              IconButton(
                icon: const Icon(Icons.arrow_forward_ios, size: 16),
                onPressed: () {
                  context.go('/contracts/${contract['id']}');
                },
              ),
            ],
          ),
          onTap: () {
            context.go('/contracts/${contract['id']}');
          },
          onLongPress: onDeleteContract != null
              ? () => _showDeleteDialog(context, contract)
              : null,
        );
      },
    );
  }
}
