import 'package:flutter/material.dart';
import 'package:fl_chart/fl_chart.dart';
import '../../models/admin_dashboard_model.dart';

class RiskDistributionChart extends StatelessWidget {
  final RiskDistribution distribution;

  const RiskDistributionChart({
    super.key,
    required this.distribution,
  });

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final total = distribution.total;

    if (total == 0) {
      return Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(
              Icons.pie_chart_outline,
              size: 64,
              color: Colors.grey[400],
            ),
            const SizedBox(height: 16),
            Text(
              'Chưa có dữ liệu',
              style: TextStyle(
                color: Colors.grey[600],
                fontSize: 16,
              ),
            ),
          ],
        ),
      );
    }

    return Card(
      elevation: 2,
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'Phân bố Rủi ro',
              style: TextStyle(
                fontSize: 18,
                fontWeight: FontWeight.bold,
                color: isDark ? Colors.white : Colors.black87,
              ),
            ),
            const SizedBox(height: 24),
            AspectRatio(
              aspectRatio: 1.5,
              child: Row(
                children: [
                  // Pie Chart
                  Expanded(
                    flex: 3,
                    child: PieChart(
                      PieChartData(
                        sectionsSpace: 2,
                        centerSpaceRadius: 50, // Reduced from 60
                        sections: [
                          PieChartSectionData(
                            value: distribution.low.toDouble(),
                            title: '${distribution.lowPercentage.toStringAsFixed(1)}%',
                            color: Colors.green,
                            radius: 70, // Reduced from 80
                            titleStyle: const TextStyle(
                              fontSize: 13, // Reduced from 14
                              fontWeight: FontWeight.bold,
                              color: Colors.white,
                            ),
                          ),
                          PieChartSectionData(
                            value: distribution.medium.toDouble(),
                            title: '${distribution.mediumPercentage.toStringAsFixed(1)}%',
                            color: Colors.orange,
                            radius: 70,
                            titleStyle: const TextStyle(
                              fontSize: 13,
                              fontWeight: FontWeight.bold,
                              color: Colors.white,
                            ),
                          ),
                          PieChartSectionData(
                            value: distribution.high.toDouble(),
                            title: '${distribution.highPercentage.toStringAsFixed(1)}%',
                            color: Colors.red,
                            radius: 70,
                            titleStyle: const TextStyle(
                              fontSize: 13,
                              fontWeight: FontWeight.bold,
                              color: Colors.white,
                            ),
                          ),
                        ],
                      ),
                    ),
                  ),
                  const SizedBox(width: 16), // Reduced from 24
                  // Legend
                  Expanded(
                    flex: 2,
                    child: Column(
                      mainAxisAlignment: MainAxisAlignment.center,
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        _buildLegendItem(
                          'Thấp',
                          distribution.low,
                          Colors.green,
                          isDark,
                        ),
                        const SizedBox(height: 12),
                        _buildLegendItem(
                          'Trung bình',
                          distribution.medium,
                          Colors.orange,
                          isDark,
                        ),
                        const SizedBox(height: 12),
                        _buildLegendItem(
                          'Cao',
                          distribution.high,
                          Colors.red,
                          isDark,
                        ),
                        const Divider(height: 24),
                        _buildLegendItem(
                          'Tổng',
                          total,
                          isDark ? Colors.grey[400]! : Colors.grey[700]!,
                          isDark,
                          isBold: true,
                        ),
                      ],
                    ),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildLegendItem(
    String label,
    int value,
    Color color,
    bool isDark, {
    bool isBold = false,
  }) {
    return Row(
      children: [
        Container(
          width: 16,
          height: 16,
          decoration: BoxDecoration(
            color: color,
            borderRadius: BorderRadius.circular(4),
          ),
        ),
        const SizedBox(width: 8),
        Expanded(
          child: Text(
            label,
            style: TextStyle(
              fontSize: 14,
              fontWeight: isBold ? FontWeight.bold : FontWeight.normal,
              color: isDark ? Colors.grey[300] : Colors.grey[700],
            ),
          ),
        ),
        Text(
          value.toString(),
          style: TextStyle(
            fontSize: 14,
            fontWeight: isBold ? FontWeight.bold : FontWeight.w600,
            color: isDark ? Colors.white : Colors.black87,
          ),
        ),
      ],
    );
  }
}
