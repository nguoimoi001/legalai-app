import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import '../../core/theme/app_theme.dart';
import '../../providers/progress_provider.dart';

class ContractProgressCard extends ConsumerWidget {
  final String contractId;

  const ContractProgressCard({
    super.key,
    required this.contractId,
  });

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final progress = ref.watch(contractProgressProvider(contractId));
    
    if (progress == null) {
      return const SizedBox.shrink();
    }

    return Card(
      margin: const EdgeInsets.only(bottom: 16),
      child: InkWell(
        onTap: () {
          if (progress.isComplete) {
            context.go('/contracts/$contractId');
          }
        },
        borderRadius: BorderRadius.circular(12),
        child: Padding(
          padding: const EdgeInsets.all(20),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              // Header
              Row(
                children: [
                  // Status icon
                  Container(
                    padding: const EdgeInsets.all(8),
                    decoration: BoxDecoration(
                      color: _getStatusColor(progress).withOpacity(0.1),
                      borderRadius: BorderRadius.circular(8),
                    ),
                    child: Icon(
                      _getStatusIcon(progress),
                      color: _getStatusColor(progress),
                      size: 24,
                    ),
                  ),
                  const SizedBox(width: 16),
                  
                  // File info
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          progress.fileName,
                          style: Theme.of(context).textTheme.titleMedium?.copyWith(
                                fontWeight: FontWeight.w600,
                              ),
                          maxLines: 1,
                          overflow: TextOverflow.ellipsis,
                        ),
                        const SizedBox(height: 4),
                        Text(
                          _getStatusText(progress),
                          style: Theme.of(context).textTheme.bodySmall?.copyWith(
                                color: _getStatusColor(progress),
                              ),
                        ),
                      ],
                    ),
                  ),
                  
                  // Progress percentage or action button
                  if (!progress.isComplete && !progress.hasError) ...[
                    Text(
                      '${progress.progress}%',
                      style: Theme.of(context).textTheme.headlineSmall?.copyWith(
                            color: AppTheme.primaryColor,
                            fontWeight: FontWeight.bold,
                          ),
                    ),
                  ] else if (progress.isComplete) ...[
                    Icon(
                      Icons.arrow_forward,
                      color: AppTheme.primaryColor,
                    ),
                  ],
                ],
              ),
              
              // Progress bar (only for processing)
              if (!progress.isComplete && !progress.hasError) ...[
                const SizedBox(height: 16),
                ClipRRect(
                  borderRadius: BorderRadius.circular(4),
                  child: LinearProgressIndicator(
                    value: progress.progress / 100,
                    minHeight: 8,
                    backgroundColor: AppTheme.borderColor,
                    valueColor: AlwaysStoppedAnimation<Color>(
                      AppTheme.primaryColor,
                    ),
                  ),
                ),
                const SizedBox(height: 8),
                Text(
                  progress.message,
                  style: Theme.of(context).textTheme.bodySmall?.copyWith(
                        color: AppTheme.textSecondary,
                      ),
                ),
                if (progress.totalClauses > 0) ...[
                  const SizedBox(height: 4),
                  Text(
                    'Điều khoản: ${progress.currentClause}/${progress.totalClauses}',
                    style: Theme.of(context).textTheme.bodySmall?.copyWith(
                          color: AppTheme.textSecondary,
                          fontWeight: FontWeight.w500,
                        ),
                  ),
                ],
              ],
              
              // Error message
              if (progress.hasError && progress.errorMessage != null) ...[
                const SizedBox(height: 12),
                Container(
                  padding: const EdgeInsets.all(12),
                  decoration: BoxDecoration(
                    color: AppTheme.riskHigh.withOpacity(0.1),
                    borderRadius: BorderRadius.circular(8),
                    border: Border.all(
                      color: AppTheme.riskHigh.withOpacity(0.3),
                    ),
                  ),
                  child: Row(
                    children: [
                      Icon(
                        Icons.error_outline,
                        color: AppTheme.riskHigh,
                        size: 20,
                      ),
                      const SizedBox(width: 8),
                      Expanded(
                        child: Text(
                          progress.errorMessage!,
                          style: Theme.of(context).textTheme.bodySmall?.copyWith(
                                color: AppTheme.riskHigh,
                              ),
                        ),
                      ),
                    ],
                  ),
                ),
              ],
            ],
          ),
        ),
      ),
    );
  }

  Color _getStatusColor(ContractProgress progress) {
    if (progress.hasError) return AppTheme.riskHigh;
    if (progress.isComplete) return AppTheme.riskLow;
    return AppTheme.primaryColor;
  }

  IconData _getStatusIcon(ContractProgress progress) {
    if (progress.hasError) return Icons.error;
    if (progress.isComplete) return Icons.check_circle;
    return Icons.hourglass_empty;
  }

  String _getStatusText(ContractProgress progress) {
    if (progress.hasError) return 'Phân tích thất bại';
    if (progress.isComplete) return 'Hoàn thành phân tích';
    return 'Đang phân tích...';
  }
}
