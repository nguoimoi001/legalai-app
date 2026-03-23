import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import '../../models/admin_dashboard_model.dart';
import '../../services/api_service.dart';
import '../../widgets/admin/admin_stat_card.dart';
import '../../widgets/admin/risk_distribution_chart.dart';
import '../../widgets/admin/contracts_trend_chart.dart';
import '../../widgets/admin/top_risk_clauses_table.dart';

// Provider for admin dashboard stats
final adminDashboardProvider = FutureProvider<AdminDashboardStats>((ref) async {
  final apiService = ref.read(apiServiceProvider);
  final response = await apiService.getAdminDashboardStats();
  return AdminDashboardStats.fromJson(response);
});

class AdminDashboardScreen extends ConsumerWidget {
  const AdminDashboardScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final statsAsync = ref.watch(adminDashboardProvider);

    return Scaffold(
      appBar: AppBar(
        title: const Text('Dashboard Admin'),
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh),
            onPressed: () {
              ref.invalidate(adminDashboardProvider);
            },
            tooltip: 'Làm mới',
          ),
        ],
      ),
      body: statsAsync.when(
        data: (stats) => _buildDashboard(context, stats),
        loading: () => const Center(
          child: CircularProgressIndicator(),
        ),
        error: (error, stack) => Center(
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              Icon(
                Icons.error_outline,
                size: 64,
                color: Colors.red[300],
              ),
              const SizedBox(height: 16),
              Text(
                'Lỗi tải dữ liệu',
                style: TextStyle(
                  fontSize: 18,
                  fontWeight: FontWeight.bold,
                  color: Colors.red[700],
                ),
              ),
              const SizedBox(height: 8),
              Text(
                error.toString(),
                style: TextStyle(
                  color: Colors.grey[600],
                ),
                textAlign: TextAlign.center,
              ),
              const SizedBox(height: 24),
              ElevatedButton.icon(
                onPressed: () {
                  ref.invalidate(adminDashboardProvider);
                },
                icon: const Icon(Icons.refresh),
                label: const Text('Thử lại'),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildDashboard(BuildContext context, AdminDashboardStats stats) {
    return SingleChildScrollView(
      padding: const EdgeInsets.all(24),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // Summary Cards
          _buildSummaryCards(context, stats),
          const SizedBox(height: 24),
          
          // Charts Row
          Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              // Risk Distribution Chart
              Expanded(
                flex: 2,
                child: RiskDistributionChart(
                  distribution: stats.riskDistribution,
                ),
              ),
              const SizedBox(width: 24),
              
              // Contracts Trend Chart
              Expanded(
                flex: 3,
                child: ContractsTrendChart(
                  data: stats.contractsByDay,
                ),
              ),
            ],
          ),
          const SizedBox(height: 24),
          
          // Top Risk Clauses Table
          TopRiskClausesTable(
            clauses: stats.topRiskClauses,
            onContractTap: (contractId) {
              context.go('/contract/$contractId');
            },
          ),
        ],
      ),
    );
  }

  Widget _buildSummaryCards(BuildContext context, AdminDashboardStats stats) {
    final avgMinutes = (stats.avgProcessingTime / 60).toStringAsFixed(1);
    
    return LayoutBuilder(
      builder: (context, constraints) {
        // Responsive grid
        final crossAxisCount = constraints.maxWidth > 1200
            ? 4
            : constraints.maxWidth > 800
                ? 2
                : 1;
        
        return GridView.count(
          crossAxisCount: crossAxisCount,
          shrinkWrap: true,
          physics: const NeverScrollableScrollPhysics(),
          mainAxisSpacing: 16,
          crossAxisSpacing: 16,
          childAspectRatio: 2.2, // Increased from 1.5 to make cards shorter
          children: [
            AdminStatCard(
              title: 'Tổng Hợp đồng',
              value: stats.totalContracts.toString(),
              icon: Icons.description,
              color: Colors.blue,
              subtitle: 'Tất cả thời gian',
            ),
            AdminStatCard(
              title: 'Hôm nay',
              value: stats.contractsToday.toString(),
              icon: Icons.today,
              color: Colors.green,
              subtitle: 'Hợp đồng mới',
            ),
            AdminStatCard(
              title: 'Tuần này',
              value: stats.contractsThisWeek.toString(),
              icon: Icons.calendar_view_week,
              color: Colors.orange,
              subtitle: '7 ngày qua',
            ),
            AdminStatCard(
              title: 'Thời gian xử lý',
              value: '$avgMinutes phút',
              icon: Icons.timer,
              color: Colors.purple,
              subtitle: 'Trung bình',
            ),
          ],
        );
      },
    );
  }
}
