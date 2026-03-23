import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import '../../core/theme/app_theme.dart';
import '../../providers/progress_provider.dart';

/// Widget nổi hiển thị tiến trình phân tích ở góc phải màn hình
/// Chỉ dùng progressProvider (data từ backend) - đơn giản và chính xác
class FloatingAnalysisWidget extends ConsumerWidget {
  const FloatingAnalysisWidget({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final progressState = ref.watch(progressProvider);
    
    // Không hiện nếu không có job nào đang chạy
    if (!progressState.hasActiveJobs) {
      return const SizedBox.shrink();
    }

    final activeContracts = progressState.activeContracts;
    final isMinimized = progressState.isMinimized;
    
    return Positioned(
      right: 16,
      bottom: 16,
      child: Material(
        elevation: 8,
        borderRadius: BorderRadius.circular(isMinimized ? 32 : 16),
        child: isMinimized 
          ? _buildMinimizedView(context, ref, activeContracts.length)
          : _buildExpandedView(context, ref, activeContracts),
      ),
    );
  }

  // Minimized view - small circular icon
  Widget _buildMinimizedView(BuildContext context, WidgetRef ref, int count) {
    return InkWell(
      onTap: () => ref.read(progressProvider.notifier).maximize(),
      borderRadius: BorderRadius.circular(32),
      child: Container(
        width: 64,
        height: 64,
        decoration: BoxDecoration(
          color: AppTheme.primaryColor,
          borderRadius: BorderRadius.circular(32),
          border: Border.all(
            color: Colors.white,
            width: 3,
          ),
        ),
        child: Stack(
          alignment: Alignment.center,
          children: [
            const Icon(Icons.psychology, color: Colors.white, size: 28),
            if (count > 0)
              Positioned(
                top: 8,
                right: 8,
                child: Container(
                  padding: const EdgeInsets.all(4),
                  decoration: const BoxDecoration(
                    color: Colors.red,
                    shape: BoxShape.circle,
                  ),
                  constraints: const BoxConstraints(
                    minWidth: 20,
                    minHeight: 20,
                  ),
                  child: Text(
                    count.toString(),
                    style: const TextStyle(
                      color: Colors.white,
                      fontSize: 10,
                      fontWeight: FontWeight.bold,
                    ),
                    textAlign: TextAlign.center,
                  ),
                ),
              ),
          ],
        ),
      ),
    );
  }

  // Expanded view - full widget
  Widget _buildExpandedView(BuildContext context, WidgetRef ref, List<ContractProgress> activeContracts) {
    return Container(
      width: 360,
      constraints: const BoxConstraints(maxHeight: 500),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(
          color: AppTheme.primaryColor.withOpacity(0.2),
          width: 2,
        ),
      ),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          // Header
          Container(
            padding: const EdgeInsets.all(12),
            decoration: BoxDecoration(
              color: AppTheme.primaryColor,
              borderRadius: const BorderRadius.only(
                topLeft: Radius.circular(14),
                topRight: Radius.circular(14),
              ),
            ),
            child: Row(
              children: [
                const Icon(Icons.psychology, color: Colors.white, size: 24),
                const SizedBox(width: 8),
                Expanded(
                  child: Text(
                    'Đang phân tích (${activeContracts.length})',
                    style: const TextStyle(
                      color: Colors.white,
                      fontWeight: FontWeight.bold,
                      fontSize: 14,
                    ),
                  ),
                ),
                IconButton(
                  icon: const Icon(Icons.minimize, color: Colors.white, size: 20),
                  onPressed: () => ref.read(progressProvider.notifier).minimize(),
                  padding: EdgeInsets.zero,
                  constraints: const BoxConstraints(minWidth: 32, minHeight: 32),
                  tooltip: 'Thu nhỏ',
                ),
              ],
            ),
          ),
          
          // Content - scrollable list of contracts
          Flexible(
            child: SingleChildScrollView(
              padding: const EdgeInsets.all(16),
              child: Column(
                children: activeContracts.map((contract) {
                  return _buildProgressItem(context, ref, contract);
                }).toList(),
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildProgressItem(BuildContext context, WidgetRef ref, ContractProgress contract) {
    final theme = Theme.of(context);
    final isComplete = contract.progress >= 100;
    
    return Container(
      margin: const EdgeInsets.only(bottom: 12),
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: isComplete 
          ? AppTheme.riskLow.withOpacity(0.1)
          : theme.colorScheme.primaryContainer.withOpacity(0.3),
        borderRadius: BorderRadius.circular(8),
        border: Border.all(
          color: isComplete
            ? AppTheme.riskLow.withOpacity(0.3)
            : theme.colorScheme.primary.withOpacity(0.2),
        ),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // Header row
          Row(
            children: [
              Icon(
                isComplete ? Icons.check_circle : Icons.description_outlined,
                size: 18,
                color: isComplete ? AppTheme.riskLow : theme.colorScheme.primary,
              ),
              const SizedBox(width: 8),
              Expanded(
                child: Text(
                  contract.fileName,
                  style: theme.textTheme.bodySmall?.copyWith(
                    fontWeight: FontWeight.w600,
                    fontSize: 13,
                  ),
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                ),
              ),
              Text(
                '${contract.progress}%',
                style: theme.textTheme.bodySmall?.copyWith(
                  fontWeight: FontWeight.bold,
                  color: isComplete ? AppTheme.riskLow : theme.colorScheme.primary,
                  fontSize: 13,
                ),
              ),
              const SizedBox(width: 4),
              IconButton(
                icon: const Icon(Icons.close, size: 16),
                onPressed: () {
                  ref.read(progressProvider.notifier).stopTracking(contract.contractId);
                },
                padding: EdgeInsets.zero,
                constraints: const BoxConstraints(minWidth: 24, minHeight: 24),
                tooltip: 'Ẩn',
              ),
            ],
          ),
          const SizedBox(height: 8),
          
          // Progress bar
          ClipRRect(
            borderRadius: BorderRadius.circular(4),
            child: LinearProgressIndicator(
              value: contract.progress / 100,
              minHeight: 6,
              backgroundColor: theme.colorScheme.surfaceVariant,
              valueColor: AlwaysStoppedAnimation<Color>(
                isComplete ? AppTheme.riskLow : theme.colorScheme.primary,
              ),
            ),
          ),
          const SizedBox(height: 6),
          
          // Status message
          Text(
            contract.totalClauses > 0
                ? '${contract.message} (${contract.currentClause}/${contract.totalClauses})'
                : contract.message,
            style: theme.textTheme.bodySmall?.copyWith(
              color: theme.colorScheme.onSurfaceVariant,
              fontSize: 11,
            ),
            maxLines: 2,
            overflow: TextOverflow.ellipsis,
          ),
          
          // View button when complete
          if (isComplete) ...[
            const SizedBox(height: 8),
            SizedBox(
              width: double.infinity,
              child: FilledButton.icon(
                onPressed: () {
                  context.go('/contracts/${contract.contractId}');
                },
                icon: const Icon(Icons.visibility, size: 16),
                label: const Text('Xem chi tiết', style: TextStyle(fontSize: 12)),
                style: FilledButton.styleFrom(
                  padding: const EdgeInsets.symmetric(vertical: 8),
                  backgroundColor: AppTheme.riskLow,
                ),
              ),
            ),
          ],
        ],
      ),
    );
  }
}
