import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:fl_chart/fl_chart.dart';
import '../../core/theme/app_theme.dart';
import '../../widgets/common/stat_card.dart';
import '../../widgets/common/recent_contracts_list.dart';
import '../../services/api_service.dart';

class DashboardScreen extends ConsumerStatefulWidget {
  const DashboardScreen({super.key});

  @override
  ConsumerState<DashboardScreen> createState() => _DashboardScreenState();
}

class _DashboardScreenState extends ConsumerState<DashboardScreen> {
  Map<String, dynamic>? _stats;
  List<dynamic>? _recentContracts;
  bool _isLoading = true;
  String? _error;

  @override
  void initState() {
    super.initState();
    _loadData();
  }

  Future<void> _loadData() async {
    try {
      setState(() {
        _isLoading = true;
        _error = null;
      });
      
      // Load stats and recent contracts in parallel
      final results = await Future.wait([
        apiService.getDashboardStats(),
        apiService.getRecentContracts(limit: 5),
      ]);

      setState(() {
        _stats = results[0] as Map<String, dynamic>;
        _recentContracts = results[1] as List<dynamic>;
        _isLoading = false;
      });
    } catch (e) {
      setState(() {
        _error = e.toString();
        _isLoading = false;
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    final isDesktop = MediaQuery.of(context).size.width >= 1024;
    final isTablet = MediaQuery.of(context).size.width >= 768;

    if (_isLoading) {
      return const Center(child: CircularProgressIndicator());
    }

    if (_error != null) {
      return Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            const Icon(Icons.error_outline, size: 48, color: Colors.red),
            const SizedBox(height: 16),
            Text('Lỗi: $_error'),
            const SizedBox(height: 16),
            ElevatedButton(
              onPressed: _loadData,
              child: const Text('Thử lại'),
            ),
          ],
        ),
      );
    }

    final stats = _stats ?? {};
    final totalContracts = stats['total_contracts'] ?? 0;
    final riskHigh = stats['risk_high'] ?? 0;
    final riskMedium = stats['risk_medium'] ?? 0;
    final riskSafe = stats['risk_safe'] ?? 0;

    return SingleChildScrollView(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // Header
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    'Tổng quan',
                    style: Theme.of(context).textTheme.displaySmall,
                  ),
                  const SizedBox(height: 4),
                  Text(
                    'Xem tổng hợp phân tích hợp đồng',
                    style: Theme.of(context).textTheme.bodyMedium,
                  ),
                ],
              ),
              ElevatedButton.icon(
                onPressed: () => context.go('/upload'),
                icon: const Icon(Icons.upload_file),
                label: const Text('Tải lên hợp đồng'),
              ),
            ],
          ),
          
          const SizedBox(height: 32),
          
          // Stats Cards
          LayoutBuilder(
            builder: (context, constraints) {
              int crossAxisCount = 1;
              if (isDesktop) {
                crossAxisCount = 4;
              } else if (isTablet) {
                crossAxisCount = 2;
              }
              
              return GridView.count(
                crossAxisCount: crossAxisCount,
                shrinkWrap: true,
                physics: const NeverScrollableScrollPhysics(),
                crossAxisSpacing: 16,
                mainAxisSpacing: 16,
                childAspectRatio: isDesktop ? 1.5 : 2,
                children: [
                  StatCard(
                    title: 'Tổng hợp đồng',
                    value: totalContracts.toString(),
                    icon: Icons.description_outlined,
                    color: AppTheme.primaryColor,
                    trend: '+12%',
                    trendUp: true,
                  ),
                  StatCard(
                    title: 'Rủi ro cao',
                    value: riskHigh.toString(),
                    icon: Icons.warning_outlined,
                    color: AppTheme.riskHigh,
                    trend: '-5%',
                    trendUp: false,
                  ),
                  StatCard(
                    title: 'Rủi ro trung bình',
                    value: riskMedium.toString(),
                    icon: Icons.info_outlined,
                    color: AppTheme.riskMedium,
                    trend: '+3%',
                    trendUp: true,
                  ),
                  StatCard(
                    title: 'An toàn',
                    value: riskSafe.toString(),
                    icon: Icons.check_circle_outlined,
                    color: AppTheme.riskLow,
                    trend: '+8%',
                    trendUp: true,
                  ),
                ],
              );
            },
          ),
          
          const SizedBox(height: 32),
          
          // Charts Section
          LayoutBuilder(
            builder: (context, constraints) {
              if (isDesktop) {
                return Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Expanded(
                      flex: 2,
                      child: _buildRiskDistributionChart(context),
                    ),
                    const SizedBox(width: 16),
                    Expanded(
                      flex: 3,
                      child: _buildCategoryChart(context),
                    ),
                  ],
                );
              } else {
                return Column(
                  children: [
                    _buildRiskDistributionChart(context),
                    const SizedBox(height: 16),
                    _buildCategoryChart(context),
                  ],
                );
              }
            },
          ),
          
          const SizedBox(height: 32),
          
          // Recent Contracts
          _buildRecentContracts(context),
        ],
      ),
    );
  }

  Widget _buildRiskDistributionChart(BuildContext context) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'Phân bố rủi ro',
              style: Theme.of(context).textTheme.titleLarge,
            ),
            const SizedBox(height: 24),
            SizedBox(
              height: 250,
              child: PieChart(
                PieChartData(
                  sectionsSpace: 2,
                  centerSpaceRadius: 60,
                  sections: [
                    PieChartSectionData(
                      value: 88,
                      title: '56%',
                      color: AppTheme.riskLow,
                      radius: 50,
                      titleStyle: const TextStyle(
                        fontSize: 14,
                        fontWeight: FontWeight.bold,
                        color: Colors.white,
                      ),
                    ),
                    PieChartSectionData(
                      value: 45,
                      title: '29%',
                      color: AppTheme.riskMedium,
                      radius: 50,
                      titleStyle: const TextStyle(
                        fontSize: 14,
                        fontWeight: FontWeight.bold,
                        color: Colors.white,
                      ),
                    ),
                    PieChartSectionData(
                      value: 23,
                      title: '15%',
                      color: AppTheme.riskHigh,
                      radius: 50,
                      titleStyle: const TextStyle(
                        fontSize: 14,
                        fontWeight: FontWeight.bold,
                        color: Colors.white,
                      ),
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 16),
            _buildLegend(context),
          ],
        ),
      ),
    );
  }

  Widget _buildLegend(BuildContext context) {
    return Column(
      children: [
        _buildLegendItem(context, 'An toàn', AppTheme.riskLow, '88 hợp đồng'),
        const SizedBox(height: 8),
        _buildLegendItem(context, 'Rủi ro trung bình', AppTheme.riskMedium, '45 hợp đồng'),
        const SizedBox(height: 8),
        _buildLegendItem(context, 'Rủi ro cao', AppTheme.riskHigh, '23 hợp đồng'),
      ],
    );
  }

  Widget _buildLegendItem(BuildContext context, String label, Color color, String value) {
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
            style: Theme.of(context).textTheme.bodyMedium,
          ),
        ),
        Text(
          value,
          style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                fontWeight: FontWeight.w600,
              ),
        ),
      ],
    );
  }

  Widget _buildCategoryChart(BuildContext context) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'Rủi ro theo danh mục',
              style: Theme.of(context).textTheme.titleLarge,
            ),
            const SizedBox(height: 24),
            SizedBox(
              height: 250,
              child: BarChart(
                BarChartData(
                  alignment: BarChartAlignment.spaceAround,
                  maxY: 50,
                  barTouchData: BarTouchData(enabled: true),
                  titlesData: FlTitlesData(
                    show: true,
                    bottomTitles: AxisTitles(
                      sideTitles: SideTitles(
                        showTitles: true,
                        getTitlesWidget: (value, meta) {
                          const titles = ['Lương', 'Giờ làm', 'Chấm dứt', 'BVDL', 'Khác'];
                          if (value.toInt() >= 0 && value.toInt() < titles.length) {
                            return Padding(
                              padding: const EdgeInsets.only(top: 8),
                              child: Text(
                                titles[value.toInt()],
                                style: Theme.of(context).textTheme.bodySmall,
                              ),
                            );
                          }
                          return const Text('');
                        },
                      ),
                    ),
                    leftTitles: AxisTitles(
                      sideTitles: SideTitles(
                        showTitles: true,
                        reservedSize: 40,
                        getTitlesWidget: (value, meta) {
                          return Text(
                            value.toInt().toString(),
                            style: Theme.of(context).textTheme.bodySmall,
                          );
                        },
                      ),
                    ),
                    topTitles: const AxisTitles(
                      sideTitles: SideTitles(showTitles: false),
                    ),
                    rightTitles: const AxisTitles(
                      sideTitles: SideTitles(showTitles: false),
                    ),
                  ),
                  gridData: FlGridData(
                    show: true,
                    drawVerticalLine: false,
                    horizontalInterval: 10,
                  ),
                  borderData: FlBorderData(show: false),
                  barGroups: [
                    _buildBarGroup(0, 12, 8, 5),
                    _buildBarGroup(1, 18, 12, 8),
                    _buildBarGroup(2, 25, 15, 10),
                    _buildBarGroup(3, 15, 10, 7),
                    _buildBarGroup(4, 10, 5, 3),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 16),
            Row(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                _buildChartLegend(context, 'An toàn', AppTheme.riskLow),
                const SizedBox(width: 16),
                _buildChartLegend(context, 'Trung bình', AppTheme.riskMedium),
                const SizedBox(width: 16),
                _buildChartLegend(context, 'Cao', AppTheme.riskHigh),
              ],
            ),
          ],
        ),
      ),
    );
  }

  BarChartGroupData _buildBarGroup(int x, double low, double medium, double high) {
    return BarChartGroupData(
      x: x,
      barRods: [
        BarChartRodData(
          toY: low,
          color: AppTheme.riskLow,
          width: 12,
          borderRadius: const BorderRadius.vertical(top: Radius.circular(4)),
        ),
        BarChartRodData(
          toY: medium,
          color: AppTheme.riskMedium,
          width: 12,
          borderRadius: const BorderRadius.vertical(top: Radius.circular(4)),
        ),
        BarChartRodData(
          toY: high,
          color: AppTheme.riskHigh,
          width: 12,
          borderRadius: const BorderRadius.vertical(top: Radius.circular(4)),
        ),
      ],
    );
  }

  Widget _buildChartLegend(BuildContext context, String label, Color color) {
    return Row(
      children: [
        Container(
          width: 12,
          height: 12,
          decoration: BoxDecoration(
            color: color,
            borderRadius: BorderRadius.circular(2),
          ),
        ),
        const SizedBox(width: 6),
        Text(
          label,
          style: Theme.of(context).textTheme.bodySmall,
        ),
      ],
    );
  }

  Widget _buildRecentContracts(BuildContext context) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Text(
                  'Hợp đồng gần đây',
                  style: Theme.of(context).textTheme.titleLarge,
                ),
                TextButton(
                  onPressed: () => context.go('/history'),
                  child: const Text('Xem tất cả'),
                ),
              ],
            ),
            const SizedBox(height: 16),
            RecentContractsList(contracts: _recentContracts),
          ],
        ),
      ),
    );
  }
}
