import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:fl_chart/fl_chart.dart';
import '../../services/api_service.dart';

/// Admin Dashboard với thống kê nâng cao
class AdminDashboardPage extends ConsumerStatefulWidget {
  const AdminDashboardPage({super.key});

  @override
  ConsumerState<AdminDashboardPage> createState() => _AdminDashboardPageState();
}

class _AdminDashboardPageState extends ConsumerState<AdminDashboardPage> {
  Map<String, dynamic>? _stats;
  bool _isLoading = true;

  @override
  void initState() {
    super.initState();
    _loadStats();
  }

  Future<void> _loadStats() async {
    setState(() => _isLoading = true);
    try {
      final apiService = ref.read(apiServiceProvider);
      final stats = await apiService.get('/api/admin/stats/dashboard');
      setState(() {
        _stats = stats;
        _isLoading = false;
      });
    } catch (e) {
      setState(() => _isLoading = false);
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Lỗi: $e'), backgroundColor: Colors.red),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('📊 Admin Dashboard'),
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh),
            onPressed: _loadStats,
          ),
        ],
      ),
      body: _isLoading
          ? const Center(child: CircularProgressIndicator())
          : SingleChildScrollView(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  // Overview Cards
                  _buildOverviewCards(),
                  const SizedBox(height: 24),
                  
                  // Charts Row
                  Row(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      // Risk Pie Chart
                      Expanded(child: _buildRiskPieChart()),
                      const SizedBox(width: 16),
                      // Contracts by Day
                      Expanded(child: _buildContractsByDayChart()),
                    ],
                  ),
                  const SizedBox(height: 24),
                  
                  // Top Risk Clauses
                  _buildTopRiskClauses(),
                ],
              ),
            ),
    );
  }

  Widget _buildOverviewCards() {
    final stats = _stats ?? {};
    
    return GridView.count(
      crossAxisCount: 4,
      shrinkWrap: true,
      physics: const NeverScrollableScrollPhysics(),
      crossAxisSpacing: 16,
      mainAxisSpacing: 16,
      childAspectRatio: 2,
      children: [
        _buildStatCard(
          'Tổng hợp đồng',
          '${stats['total_contracts'] ?? 0}',
          Icons.description,
          Colors.blue,
        ),
        _buildStatCard(
          'Hôm nay',
          '${stats['contracts_today'] ?? 0}',
          Icons.today,
          Colors.green,
        ),
        _buildStatCard(
          'Tuần này',
          '${stats['contracts_this_week'] ?? 0}',
          Icons.date_range,
          Colors.orange,
        ),
        _buildStatCard(
          'Thời gian TB',
          '${(stats['avg_processing_time'] ?? 0).toStringAsFixed(1)}s',
          Icons.timer,
          Colors.purple,
        ),
      ],
    );
  }

  Widget _buildStatCard(String title, String value, IconData icon, Color color) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Icon(icon, color: color, size: 32),
                Text(
                  value,
                  style: TextStyle(
                    fontSize: 28,
                    fontWeight: FontWeight.bold,
                    color: color,
                  ),
                ),
              ],
            ),
            const SizedBox(height: 8),
            Text(
              title,
              style: TextStyle(color: Colors.grey[600]),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildRiskPieChart() {
    final distribution = _stats?['risk_distribution'] as Map<String, dynamic>? ?? {};
    final low = (distribution['low'] ?? 0).toDouble();
    final medium = (distribution['medium'] ?? 0).toDouble();
    final high = (distribution['high'] ?? 0).toDouble();
    final total = low + medium + high;

    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text(
              'Phân bố Rủi ro',
              style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 16),
            SizedBox(
              height: 200,
              child: total > 0
                  ? PieChart(
                      PieChartData(
                        sections: [
                          PieChartSectionData(
                            value: low,
                            title: '${((low / total) * 100).toStringAsFixed(0)}%',
                            color: Colors.green,
                            radius: 60,
                            titleStyle: const TextStyle(
                              color: Colors.white,
                              fontWeight: FontWeight.bold,
                            ),
                          ),
                          PieChartSectionData(
                            value: medium,
                            title: '${((medium / total) * 100).toStringAsFixed(0)}%',
                            color: Colors.orange,
                            radius: 60,
                            titleStyle: const TextStyle(
                              color: Colors.white,
                              fontWeight: FontWeight.bold,
                            ),
                          ),
                          PieChartSectionData(
                            value: high,
                            title: '${((high / total) * 100).toStringAsFixed(0)}%',
                            color: Colors.red,
                            radius: 60,
                            titleStyle: const TextStyle(
                              color: Colors.white,
                              fontWeight: FontWeight.bold,
                            ),
                          ),
                        ],
                        centerSpaceRadius: 40,
                        sectionsSpace: 2,
                      ),
                    )
                  : const Center(child: Text('Chưa có dữ liệu')),
            ),
            const SizedBox(height: 16),
            // Legend
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceEvenly,
              children: [
                _buildLegend('An toàn', Colors.green, low.toInt()),
                _buildLegend('Cảnh báo', Colors.orange, medium.toInt()),
                _buildLegend('Rủi ro', Colors.red, high.toInt()),
              ],
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildLegend(String label, Color color, int count) {
    return Row(
      children: [
        Container(
          width: 12,
          height: 12,
          decoration: BoxDecoration(color: color, shape: BoxShape.circle),
        ),
        const SizedBox(width: 4),
        Text('$label ($count)'),
      ],
    );
  }

  Widget _buildContractsByDayChart() {
    final contractsByDay = _stats?['contracts_by_day'] as List<dynamic>? ?? [];

    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text(
              'Hợp đồng theo ngày (7 ngày)',
              style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 16),
            SizedBox(
              height: 200,
              child: contractsByDay.isNotEmpty
                  ? BarChart(
                      BarChartData(
                        alignment: BarChartAlignment.spaceAround,
                        maxY: (contractsByDay.map((e) => (e['count'] as int).toDouble()).reduce((a, b) => a > b ? a : b) * 1.2).clamp(5, double.infinity),
                        barGroups: contractsByDay.asMap().entries.map((entry) {
                          final index = entry.key;
                          final data = entry.value;
                          return BarChartGroupData(
                            x: index,
                            barRods: [
                              BarChartRodData(
                                toY: (data['count'] as int).toDouble(),
                                color: Colors.blue,
                                width: 20,
                                borderRadius: const BorderRadius.vertical(top: Radius.circular(4)),
                              ),
                            ],
                          );
                        }).toList(),
                        titlesData: FlTitlesData(
                          leftTitles: const AxisTitles(
                            sideTitles: SideTitles(showTitles: false),
                          ),
                          rightTitles: const AxisTitles(
                            sideTitles: SideTitles(showTitles: false),
                          ),
                          topTitles: const AxisTitles(
                            sideTitles: SideTitles(showTitles: false),
                          ),
                          bottomTitles: AxisTitles(
                            sideTitles: SideTitles(
                              showTitles: true,
                              getTitlesWidget: (value, meta) {
                                if (value.toInt() < contractsByDay.length) {
                                  final date = contractsByDay[value.toInt()]['date'] as String;
                                  return Text(
                                    date.substring(5), // MM-DD
                                    style: const TextStyle(fontSize: 10),
                                  );
                                }
                                return const Text('');
                              },
                            ),
                          ),
                        ),
                        borderData: FlBorderData(show: false),
                        gridData: const FlGridData(show: false),
                      ),
                    )
                  : const Center(child: Text('Chưa có dữ liệu')),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildTopRiskClauses() {
    final topClauses = _stats?['top_risk_clauses'] as List<dynamic>? ?? [];

    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                const Icon(Icons.warning, color: Colors.red),
                const SizedBox(width: 8),
                const Text(
                  'Top Điều khoản Rủi ro cao',
                  style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
                ),
                const Spacer(),
                Text(
                  '${topClauses.length} điều khoản',
                  style: TextStyle(color: Colors.grey[600]),
                ),
              ],
            ),
            const Divider(),
            if (topClauses.isEmpty)
              const Padding(
                padding: EdgeInsets.all(16),
                child: Text('Không có điều khoản rủi ro cao'),
              )
            else
              ListView.builder(
                shrinkWrap: true,
                physics: const NeverScrollableScrollPhysics(),
                itemCount: topClauses.length,
                itemBuilder: (context, index) {
                  final clause = topClauses[index];
                  return ListTile(
                    leading: CircleAvatar(
                      backgroundColor: Colors.red.withOpacity(0.1),
                      child: Text(
                        '${index + 1}',
                        style: const TextStyle(color: Colors.red, fontWeight: FontWeight.bold),
                      ),
                    ),
                    title: Text(clause['title'] ?? 'Unknown'),
                    subtitle: Text(
                      clause['content_preview'] ?? '',
                      maxLines: 2,
                      overflow: TextOverflow.ellipsis,
                    ),
                    trailing: Column(
                      mainAxisAlignment: MainAxisAlignment.center,
                      crossAxisAlignment: CrossAxisAlignment.end,
                      children: [
                        Text(
                          'Score: ${(clause['risk_score'] ?? 0).toStringAsFixed(2)}',
                          style: const TextStyle(color: Colors.red, fontWeight: FontWeight.bold),
                        ),
                        Text(
                          clause['category'] ?? '',
                          style: TextStyle(fontSize: 12, color: Colors.grey[600]),
                        ),
                      ],
                    ),
                    onTap: () {
                      // Navigate to contract detail
                    },
                  );
                },
              ),
          ],
        ),
      ),
    );
  }
}
