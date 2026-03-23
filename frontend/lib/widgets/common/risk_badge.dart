import 'package:flutter/material.dart';
import '../../core/theme/app_theme.dart';

class RiskBadge extends StatelessWidget {
  final String riskLevel;
  final bool showIcon;
  final bool compact;

  const RiskBadge({
    super.key,
    required this.riskLevel,
    this.showIcon = true,
    this.compact = false,
  });

  @override
  Widget build(BuildContext context) {
    final color = AppTheme.getRiskColor(riskLevel);
    final icon = AppTheme.getRiskIcon(riskLevel);
    final label = _getRiskLabel(riskLevel);

    return Container(
      padding: compact
          ? const EdgeInsets.symmetric(horizontal: 8, vertical: 4)
          : const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
      decoration: BoxDecoration(
        color: color.withOpacity(0.1),
        borderRadius: BorderRadius.circular(compact ? 4 : 6),
        border: Border.all(
          color: color.withOpacity(0.3),
          width: 1,
        ),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          if (showIcon) ...[
            Icon(
              icon,
              size: compact ? 14 : 16,
              color: color,
            ),
            SizedBox(width: compact ? 4 : 6),
          ],
          Text(
            label,
            style: Theme.of(context).textTheme.bodySmall?.copyWith(
                  color: color,
                  fontWeight: FontWeight.w600,
                  fontSize: compact ? 11 : 12,
                ),
          ),
        ],
      ),
    );
  }

  String _getRiskLabel(String riskLevel) {
    switch (riskLevel.toLowerCase()) {
      case 'low':
      case 'thấp':
        return 'An toàn';
      case 'medium':
      case 'trung bình':
        return 'Trung bình';
      case 'high':
      case 'cao':
        return 'Rủi ro cao';
      default:
        return 'Không xác định';
    }
  }
}
